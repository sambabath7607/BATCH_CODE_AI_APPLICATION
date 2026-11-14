"""Logique du commerce : commandes, paiement unique, abonnements (création, renouvellement, annulation),
remboursements, rôle « client », notifications. Les vues n'appellent que ces fonctions.

Stripe : on utilise Stripe Checkout (page de paiement hébergée par Stripe). Aucune donnée de carte ne passe par nos serveurs.
"""
import logging
from datetime import datetime, timezone as dt_timezone
from decimal import ROUND_HALF_UP, Decimal

import stripe
from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from accounts.roles import CUSTOMER, add_role
from core.services import audit
from marketplace.services import PaymentNotConfigured, _configure_stripe, compute_tax
from notifications.models import Notification
from notifications.services import Msg, notify

from .models import Order, OrderItem, Payment, Subscription, SubscriptionPlan

logger = logging.getLogger(__name__)
CENT = Decimal("0.01")

__all__ = ["PaymentNotConfigured", "create_order", "start_order_checkout", "start_subscription_checkout", "fulfill_order",
           "apply_stripe_subscription", "cancel_subscription", "resume_subscription", "refund_payment", "become_customer"]


def _safe_url(name, fallback="/"):
    """Adresse d'une page de l'espace client (ou une adresse de repli si elle n'existe pas)."""
    from django.urls import NoReverseMatch

    try:
        return reverse(name)
    except NoReverseMatch:
        return fallback


def _cents(amount):
    return int((Decimal(amount) * 100).to_integral_value(rounding=ROUND_HALF_UP))


def _from_cents(value):
    return (Decimal(value or 0) / 100).quantize(CENT)


def become_customer(user):
    """Premier achat : ajoute le rôle « client » (P7.14) et le note dans le journal d'audit."""
    if add_role(user, CUSTOMER):
        audit("role.customer_added", actor=user, target=user)


# ------------------------------------------------------------------ commandes et paiement unique

def create_order(user, lines, kind=Order.Kind.ONE_TIME, note=""):
    """`lines` : liste de (objet_vendu_ou_None, description, prix_unitaire, quantité). Les taxes viennent de TAX_RATES."""
    if not lines:
        raise ValueError("Commande vide.")
    with transaction.atomic():
        order = Order.objects.create(user=user, kind=kind, note=note[:255], currency=settings.CURRENCY)
        subtotal = Decimal("0.00")
        for obj, description, unit_price, quantity in lines:
            unit_price = Decimal(unit_price).quantize(CENT)
            if unit_price < 0 or quantity < 1:
                raise ValueError("Ligne de commande invalide.")
            amount = (unit_price * quantity).quantize(CENT)
            OrderItem.objects.create(order=order, item=obj, description=description[:255], unit_price=unit_price,
                                     quantity=quantity, amount=amount)
            subtotal += amount
        tax, detail = compute_tax(subtotal)
        order.subtotal, order.tax_amount, order.tax_detail = subtotal, tax, [f"{k}: {v}" for k, v in detail.items()]
        order.total = subtotal + tax
        order.save(update_fields=["subtotal", "tax_amount", "tax_detail", "total"])
    return order


def start_order_checkout(order, cancel_path="/", division=""):
    """Ouvre une session Stripe Checkout (paiement unique) et renvoie son adresse."""
    _configure_stripe()
    line_items = [{"quantity": item.quantity, "price_data": {
        "currency": order.currency, "unit_amount": _cents(item.unit_price), "product_data": {"name": item.description}}}
        for item in order.items.all() if item.unit_price > 0]
    if order.tax_amount > 0:
        line_items.append({"quantity": 1, "price_data": {"currency": order.currency, "unit_amount": _cents(order.tax_amount),
                                                          "product_data": {"name": "Taxes (" + ", ".join(order.tax_detail) + ")"}}})
    session = stripe.checkout.Session.create(
        mode="payment", line_items=line_items, customer_email=order.user.email or None, client_reference_id=f"billing-{order.pk}",
        metadata={"kind": "billing_order", "order_id": str(order.pk), "user_id": str(order.user_id), "division": division},
        payment_intent_data={"metadata": {"kind": "billing_order", "order_id": str(order.pk)}},
        success_url=f"{settings.SITE_URL}{reverse('billing:checkout_success')}?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.SITE_URL}{cancel_path}",
    )
    order.stripe_session_id = session.id
    order.save(update_fields=["stripe_session_id"])
    return session.url


def fulfill_order(order, payment_intent=""):
    """Marque la commande payée (sans danger si appelée deux fois), donne le rôle client et prévient tout le monde."""
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status == Order.Status.PAID:
            return order
        order.status = Order.Status.PAID
        order.paid_at = timezone.now()
        if payment_intent:
            order.stripe_payment_intent = payment_intent
        order.save(update_fields=["status", "paid_at", "stripe_payment_intent"])
    become_customer(order.user)
    descriptions = ", ".join(order.items.values_list("description", flat=True))
    notify(order.user, Msg("Paiement reçu"), Msg("Merci ! Votre commande %(number)s est confirmée : %(items)s.",
                                                 number=order.number, items=descriptions),
           url=_safe_url("dashboard:orders"), kind=Notification.Kind.PURCHASE, email=True)
    _notify_sales(f"Nouvelle commande payée {order.number} ({order.total} $)", f"{order.user} · {order.user.email}\n{descriptions}")
    audit("billing.order.paid", actor=order.user, target=order, total=str(order.total))
    _emit("billing.order.paid", {"order": order.number, "total": str(order.total), "kind": order.kind, "items": descriptions,
                                 "email": order.user.email}, order.user)
    return order


def confirm_order_session(order, session_id):
    """Retour de Stripe : vérifie la session auprès de Stripe avant de confirmer (le webhook confirme aussi)."""
    if not session_id or session_id != order.stripe_session_id:
        return order
    _configure_stripe()
    session = stripe.checkout.Session.retrieve(session_id)
    if session.get("payment_status") == "paid":
        intent = session.get("payment_intent")
        return fulfill_order(order, intent if isinstance(intent, str) else getattr(intent, "id", ""))
    return order


def _emit(event, payload, user):
    """Événement pour Batch Automation (workflows déclenchés par un événement). Jamais bloquant."""
    try:
        from automation.services import emit

        emit(event, payload, user)
    except Exception:
        logger.exception("Événement %s non transmis aux automatisations", event)


def _notify_sales(subject, body):
    from core.tasks import send_email_task

    if settings.SALES_EMAIL:
        send_email_task.delay(f"[Batch Code IA] {subject}", body, [settings.SALES_EMAIL])


# ------------------------------------------------------------------ abonnements

def start_subscription_checkout(user, plan):
    """Ouvre une session Stripe Checkout en mode abonnement (renouvellement automatique géré par Stripe)."""
    if not plan.is_active:
        raise ValueError("Ce plan n'est plus proposé.")
    if Subscription.objects.active().filter(user=user, plan=plan).exists():
        raise ValueError("Vous êtes déjà abonné à ce plan.")
    _configure_stripe()
    if plan.stripe_price_id:
        line_items = [{"price": plan.stripe_price_id, "quantity": 1}]
    else:
        line_items = [{"quantity": 1, "price_data": {
            "currency": plan.currency, "unit_amount": _cents(plan.price), "recurring": {"interval": plan.interval},
            "product_data": {"name": f"{plan.product.name if plan.product_id else 'Batch Code IA'} · {plan.name}"}}}]
        tax, detail = compute_tax(plan.price)
        if tax > 0:
            line_items.append({"quantity": 1, "price_data": {
                "currency": plan.currency, "unit_amount": _cents(tax), "recurring": {"interval": plan.interval},
                "product_data": {"name": "Taxes (" + ", ".join(detail) + ")"}}})
    meta = {"kind": "billing_subscription", "user_id": str(user.pk), "plan_id": str(plan.pk), "division": plan.division}
    sub_data = {"metadata": meta}
    if plan.trial_days:
        sub_data["trial_period_days"] = plan.trial_days
    session = stripe.checkout.Session.create(
        mode="subscription", line_items=line_items, customer_email=user.email or None,
        client_reference_id=f"plan-{plan.pk}-user-{user.pk}", metadata=meta, subscription_data=sub_data,
        success_url=f"{settings.SITE_URL}{reverse('billing:subscription_success')}?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.SITE_URL}{reverse('solutions:pricing')}",
    )
    return session.url


def _period_end(sub):
    ts = sub.get("current_period_end")
    if ts is None:
        items = (sub.get("items") or {}).get("data") or []
        ts = items[0].get("current_period_end") if items else None
    return datetime.fromtimestamp(ts, tz=dt_timezone.utc) if ts else None


def apply_stripe_subscription(sub):
    """Met le miroir local à jour d'après un abonnement Stripe (création, renouvellement, impayé, annulation)."""
    from accounts.models import User

    from .access import sync_academy_access

    meta = sub.get("metadata") or {}
    user = User.objects.filter(pk=meta.get("user_id")).first()
    plan = SubscriptionPlan.objects.filter(pk=meta.get("plan_id")).first()
    if user is None or plan is None:
        logger.warning("Abonnement Stripe %s sans utilisateur ou plan connu", sub.get("id"))
        return None
    local, created = Subscription.objects.get_or_create(stripe_subscription_id=sub["id"], defaults={"user": user, "plan": plan})
    was_active = local.is_active
    local.status = sub.get("status") or local.status
    local.cancel_at_period_end = bool(sub.get("cancel_at_period_end"))
    local.current_period_end = _period_end(sub) or local.current_period_end
    customer = sub.get("customer")
    local.stripe_customer_id = customer if isinstance(customer, str) else (getattr(customer, "id", "") or local.stripe_customer_id)
    if local.status == Subscription.Status.CANCELED and not local.canceled_at:
        local.canceled_at = timezone.now()
    local.save()
    if local.is_active and not was_active:
        become_customer(user)
        notify(user, Msg("Abonnement actif"), Msg("Votre abonnement « %(plan)s » est actif.", plan=plan.name),
               url=_safe_url("dashboard:subscriptions"), kind=Notification.Kind.PURCHASE, email=True)
        _notify_sales(f"Nouvel abonnement : {plan.name}", f"{user} · {user.email} · {plan.price} $/{plan.interval}")
        audit("billing.subscription.active", actor=user, target=local)
        _emit("billing.subscription.active", {"plan": plan.name, "price": str(plan.price), "interval": plan.interval,
                                              "email": user.email}, user)
    elif was_active and not local.is_active:
        notify(user, Msg("Abonnement terminé"), Msg("Votre abonnement « %(plan)s » n'est plus actif.", plan=plan.name),
               url=_safe_url("dashboard:subscriptions"), email=True)
        audit("billing.subscription.inactive", actor=user, target=local, status=local.status)
    sync_academy_access(user)
    _notify_youtube_bridge(user, plan)
    return local


def _notify_youtube_bridge(user, plan):
    """Abonnement YouTube Uploader : prévient le service (offre Pro ou Gratuit) par le pont signé."""
    from .ponts import is_youtube_plan, notify_bridge

    if is_youtube_plan(plan):
        notify_bridge(user)


def sync_subscription_session(user, session_id):
    """Retour de Stripe après un abonnement : synchronise tout de suite (le webhook le fait aussi)."""
    _configure_stripe()
    session = stripe.checkout.Session.retrieve(session_id, expand=["subscription"])
    if (session.get("metadata") or {}).get("user_id") != str(user.pk):
        raise PermissionError("Cette session n'est pas la vôtre.")
    sub = session.get("subscription")
    if sub and not isinstance(sub, str):
        return apply_stripe_subscription(sub)
    return None


def cancel_subscription(subscription, at_period_end=True):
    """Annulation : à la fin de la période payée (par défaut) ou immédiatement."""
    _configure_stripe()
    if at_period_end:
        stripe.Subscription.modify(subscription.stripe_subscription_id, cancel_at_period_end=True)
        subscription.cancel_at_period_end = True
        subscription.save(update_fields=["cancel_at_period_end", "updated_at"])
    else:
        stripe.Subscription.cancel(subscription.stripe_subscription_id)
        subscription.status = Subscription.Status.CANCELED
        subscription.canceled_at = timezone.now()
        subscription.save(update_fields=["status", "canceled_at", "updated_at"])
        from .access import sync_academy_access

        sync_academy_access(subscription.user)
        _notify_youtube_bridge(subscription.user, subscription.plan)
    audit("billing.subscription.cancel", actor=subscription.user, target=subscription, at_period_end=at_period_end)
    return subscription


def resume_subscription(subscription):
    _configure_stripe()
    stripe.Subscription.modify(subscription.stripe_subscription_id, cancel_at_period_end=False)
    subscription.cancel_at_period_end = False
    subscription.save(update_fields=["cancel_at_period_end", "updated_at"])
    audit("billing.subscription.resume", actor=subscription.user, target=subscription)
    return subscription


# ------------------------------------------------------------------ remboursements

def refund_payment(payment, amount=None, actor=None, reason=""):
    """Rembourse tout ou partie d'un paiement via Stripe. Le webhook charge.refunded confirme aussi le montant."""
    if payment.status in (Payment.Status.REFUNDED, Payment.Status.FAILED) or payment.kind == Payment.Kind.REFUND:
        raise ValueError("Ce paiement ne peut pas être remboursé.")
    remaining = payment.amount - payment.refunded_amount
    amount = remaining if amount is None else Decimal(amount).quantize(CENT)
    if amount <= 0 or amount > remaining:
        raise ValueError("Montant de remboursement invalide.")
    if not payment.payment_intent:
        raise ValueError("Paiement sans référence Stripe remboursable.")
    _configure_stripe()
    refund = stripe.Refund.create(payment_intent=payment.payment_intent, amount=_cents(amount),
                                  metadata={"payment_id": str(payment.pk), "reason": reason[:200]})
    record_refund(payment, amount, refund.id)
    audit("billing.payment.refund", actor=actor, target=payment, amount=str(amount), reason=reason[:200])
    return payment


def record_refund(payment, amount, reference):
    """Inscrit un remboursement (idempotent par référence Stripe) et met le paiement d'origine à jour."""
    with transaction.atomic():
        payment = Payment.objects.select_for_update().get(pk=payment.pk)
        _, created = Payment.objects.get_or_create(provider_reference=reference, defaults={
            "user": payment.user, "kind": Payment.Kind.REFUND, "status": Payment.Status.SUCCEEDED, "source": payment.source,
            "division": payment.division, "amount": -amount, "currency": payment.currency, "order": payment.order,
            "academy_order": payment.academy_order, "subscription": payment.subscription,
            "description": f"Remboursement · {payment.description}"[:255], "payment_intent": payment.payment_intent})
        if not created:
            return payment
        payment.refunded_amount = min(payment.amount, payment.refunded_amount + amount)
        payment.status = Payment.Status.REFUNDED if payment.refunded_amount >= payment.amount else Payment.Status.PARTIALLY_REFUNDED
        payment.save(update_fields=["refunded_amount", "status"])
        if payment.order_id and payment.status == Payment.Status.REFUNDED:
            Order.objects.filter(pk=payment.order_id).update(status=Order.Status.REFUNDED)
    if payment.user:
        notify(payment.user, Msg("Remboursement effectué"), Msg("Un remboursement de %(amount)s $ a été effectué.", amount=amount),
               url=_safe_url("dashboard:billing"), email=True)
    return payment
