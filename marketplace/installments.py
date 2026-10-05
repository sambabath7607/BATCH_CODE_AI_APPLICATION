"""Mensualités : abonnement Stripe limité à N paiements, accès dès le premier."""
from django.utils.translation import gettext
import logging
from decimal import Decimal

import stripe
from django.conf import settings
from django.db import IntegrityError, transaction

from learning.models import Enrollment
from notifications.services import Msg, notify

from .models import InstallmentPayment, InstallmentPlan
from .services import _configure_stripe, fulfill_order

logger = logging.getLogger(__name__)


def installment_allowed(total, n):
    return n in settings.INSTALLMENT_OPTIONS and Decimal(total) >= settings.INSTALLMENT_MIN_TOTAL


def split_installments(total, n):
    """(montant mensuel en cents, reste en cents ajouté au premier paiement)."""
    cents = int((Decimal(total) * 100).to_integral_value())
    return cents // n, cents % n


def checkout_line_items(order):
    base, remainder = split_installments(order.total, order.installment_plan.total_count)
    title = ", ".join(i.course.title for i in order.items.select_related("course"))
    items = [{
        "quantity": 1,
        "price_data": {
            "currency": order.currency, "unit_amount": base, "recurring": {"interval": "month"},
            "product_data": {"name": gettext("%(title)s (mensualité)") % {"title": title}},
        },
    }]
    if remainder:  # quelques cents, ajoutés une seule fois à la première facture
        items.append({"quantity": 1, "price_data": {
            "currency": order.currency, "unit_amount": remainder, "product_data": {"name": gettext("Ajustement du premier paiement")},
        }})
    return items


def record_payment(plan, invoice_id, payment_intent, amount):
    """Enregistre un paiement de mensualité (une seule fois par facture) et arrête l'abonnement après le dernier."""
    try:
        with transaction.atomic():
            InstallmentPayment.objects.create(
                plan=plan, stripe_invoice_id=invoice_id, payment_intent=payment_intent or "", amount=amount
            )
    except IntegrityError:
        return plan  # déjà compté
    plan = InstallmentPlan.objects.get(pk=plan.pk)
    plan.paid_count = plan.payments.count()
    if plan.status in (InstallmentPlan.Status.PENDING, InstallmentPlan.Status.ACTIVE):
        plan.status = InstallmentPlan.Status.ACTIVE
    if plan.paid_count >= plan.total_count and plan.status == InstallmentPlan.Status.ACTIVE:
        plan.status = InstallmentPlan.Status.COMPLETED
        plan.save()
        _stop_subscription(plan)
        notify(plan.order.user, Msg("Paiement terminé"), Msg("Dernière mensualité reçue pour %(number)s. Merci!", number=plan.order.number), url="/commandes/")
    else:
        plan.save()
    return plan


def _stop_subscription(plan):
    if not plan.stripe_subscription_id:
        return
    try:
        _configure_stripe()
        stripe.Subscription.cancel(plan.stripe_subscription_id)
    except stripe.StripeError:
        logger.exception("Impossible d'arrêter l'abonnement %s (à faire dans Stripe)", plan.stripe_subscription_id)


def plan_for_event(subscription_id="", metadata=None):
    plan = InstallmentPlan.objects.filter(stripe_subscription_id=subscription_id).first() if subscription_id else None
    if plan is None and metadata and metadata.get("order_id"):
        plan = InstallmentPlan.objects.filter(order_id=metadata["order_id"]).first()
        if plan and subscription_id and not plan.stripe_subscription_id:
            plan.stripe_subscription_id = subscription_id
            plan.save(update_fields=["stripe_subscription_id"])
    return plan


def handle_event(event):
    """Événements Stripe liés aux mensualités. Retourne True si l'événement a été reconnu."""
    kind, obj = event["type"], event["data"]["object"]
    if kind == "invoice.paid":
        details = obj.get("subscription_details") or {}
        plan = plan_for_event(obj.get("subscription") or "", details.get("metadata") or obj.get("metadata"))
        if plan is None:
            return False
        amount = Decimal(obj.get("amount_paid", 0)) / 100
        record_payment(plan, obj["id"], obj.get("payment_intent"), amount)
        fulfill_order(plan.order)  # sans effet si déjà fait
        return True
    if kind == "invoice.payment_failed":
        details = obj.get("subscription_details") or {}
        plan = plan_for_event(obj.get("subscription") or "", details.get("metadata") or obj.get("metadata"))
        if plan and plan.status == InstallmentPlan.Status.ACTIVE:
            notify(plan.order.user, Msg("Mensualité refusée"),
                   Msg("Le paiement de %(number)s a échoué. Mettez à jour votre carte pour garder votre accès.", number=plan.order.number),
                   url="/commandes/", email=True)
        return plan is not None
    if kind == "customer.subscription.deleted":
        plan = plan_for_event(obj.get("id") or "", obj.get("metadata"))
        if plan and plan.status == InstallmentPlan.Status.ACTIVE and plan.paid_count < plan.total_count:
            default_plan(plan)
        return plan is not None
    if kind == "checkout.session.completed" and obj.get("mode") == "subscription":
        plan = plan_for_event(obj.get("subscription") or "", obj.get("metadata"))
        return plan is not None
    return False


def default_plan(plan):
    """Mensualités impayées : l'accès à la formation est retiré (les paiements reçus restent acquis)."""
    plan.status = InstallmentPlan.Status.DEFAULTED
    plan.save(update_fields=["status"])
    Enrollment.objects.filter(order_item__order=plan.order).delete()
    notify(plan.order.user, Msg("Accès suspendu"),
           Msg("Les mensualités de %(number)s n'ont pas pu être prélevées. Contactez-nous pour régulariser.", number=plan.order.number),
           url="/contact/", email=True)


def cancel_and_refund(order):
    """Remboursement d'une commande en mensualités : arrête l'abonnement et rembourse chaque paiement reçu."""
    plan = order.installment_plan
    _stop_subscription(plan)
    _configure_stripe()
    for payment in plan.payments.all():
        if payment.payment_intent:
            stripe.Refund.create(payment_intent=payment.payment_intent, idempotency_key=f"refund-{order.pk}-{payment.pk}")
    plan.status = InstallmentPlan.Status.CANCELLED
    plan.save(update_fields=["status"])
