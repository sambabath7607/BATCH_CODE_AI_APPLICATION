"""Registre des paiements : chaque argent reçu par Stripe est inscrit une seule fois dans `Payment`,
quelle que soit son origine (formations, abonnements, sessions, mensualités, services, logiciels).

Appelé au tout début du webhook Stripe (marketplace.views.stripe_webhook), avant les traitements propres
à chaque module ; il ne « consomme » pas l'événement. Idempotent : `provider_reference` est unique.

- checkout.session.completed (mode « payment ») → paiement unique
- invoice.paid (montant > 0)                      → premier paiement ou renouvellement d'abonnement
- charge.refunded                                  → remboursement (montant cumulé)
"""
import logging
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from .models import Order, Payment, Subscription

logger = logging.getLogger(__name__)
CENT = Decimal("0.01")


def _amount(cents):
    return (Decimal(cents or 0) / 100).quantize(CENT)


def _user(meta=None, email=""):
    User = get_user_model()
    meta = meta or {}
    if meta.get("user_id"):
        user = User.objects.filter(pk=meta["user_id"]).first()
        if user:
            return user
    if email:
        return User.objects.filter(email__iexact=email).first()
    return None


def _session_payment(session):
    meta = session.get("metadata") or {}
    kind = meta.get("kind", "")
    intent = session.get("payment_intent")
    intent = intent if isinstance(intent, str) else (getattr(intent, "id", "") or "")
    email = (session.get("customer_details") or {}).get("email") or session.get("customer_email") or ""
    values = {"kind": Payment.Kind.ONE_TIME, "amount": _amount(session.get("amount_total")),
              "currency": (session.get("currency") or "cad").lower(), "payment_intent": intent, "division": meta.get("division", "")}
    user = _user(meta, email)
    if kind == "billing_order":
        order = Order.objects.filter(pk=meta.get("order_id")).first()
        values.update(source=Payment.Source.PLATFORM, order=order,
                      description=", ".join(order.items.values_list("description", flat=True))[:255] if order else "Commande")
        user = user or (order.user if order else None)
    elif kind == "cohorte":
        from cohortes.models import Reservation

        reservation = Reservation.objects.select_related("session", "user").filter(pk=meta.get("reservation_id")).first()
        values.update(source=Payment.Source.SESSION, division="academy",
                      description=f"Session : {reservation.session}"[:255] if reservation else "Session de formation")
        user = user or (getattr(reservation, "user", None))
    elif meta.get("order_id"):
        from marketplace.models import Order as AcademyOrder

        academy = AcademyOrder.objects.filter(pk=meta.get("order_id")).first()
        values.update(source=Payment.Source.ACADEMY, academy_order=academy, division="academy",
                      description=(", ".join(academy.items.values_list("course__title", flat=True)) if academy else "Formation")[:255])
        user = user or (academy.user if academy else None)
    else:
        values.update(source=Payment.Source.PLATFORM, description="Paiement")
    values["user"] = user
    return intent or session.get("id"), values


def _invoice_meta(invoice):
    """Métadonnées de l'abonnement d'une facture Stripe (plusieurs emplacements selon la version de l'API)."""
    parent = (invoice.get("parent") or {}).get("subscription_details") or {}
    if parent.get("metadata"):
        return parent["metadata"], parent.get("subscription") or invoice.get("subscription")
    details = invoice.get("subscription_details") or {}
    if details.get("metadata"):
        return details["metadata"], invoice.get("subscription")
    lines = ((invoice.get("lines") or {}).get("data") or [])
    return (lines[0].get("metadata") or {}) if lines else {}, invoice.get("subscription")


def _invoice_payment(invoice):
    meta, sub_id = _invoice_meta(invoice)
    sub_id = sub_id if isinstance(sub_id, str) else getattr(sub_id, "id", "")
    kind = meta.get("kind", "")
    first = invoice.get("billing_reason") == "subscription_create"
    intent = invoice.get("payment_intent") or ""
    intent = intent if isinstance(intent, str) else getattr(intent, "id", "")
    values = {"kind": Payment.Kind.SUBSCRIPTION if first else Payment.Kind.RENEWAL, "amount": _amount(invoice.get("amount_paid")),
              "currency": (invoice.get("currency") or "cad").lower(), "payment_intent": intent, "division": meta.get("division", ""),
              "user": _user(meta, invoice.get("customer_email") or "")}
    if kind == "billing_subscription":
        local = Subscription.objects.select_related("plan").filter(stripe_subscription_id=sub_id).first()
        values.update(source=Payment.Source.PLATFORM, subscription=local,
                      description=f"Abonnement : {local.plan.name}" if local else "Abonnement")
    elif kind == "membership":
        values.update(source=Payment.Source.MEMBERSHIP, division="academy", description="Abonnement Notions de base")
    elif meta.get("order_id"):
        from marketplace.models import Order as AcademyOrder

        academy = AcademyOrder.objects.filter(pk=meta.get("order_id")).first()
        values.update(source=Payment.Source.INSTALLMENT, division="academy", academy_order=academy, description="Mensualité de formation")
        values["user"] = values["user"] or (academy.user if academy else None)
    else:
        values.update(source=Payment.Source.PLATFORM, description="Abonnement")
    return invoice.get("id"), values


def record(reference, values):
    """Inscrit un paiement réussi une seule fois, puis émet sa facture (tâche de fond)."""
    if not reference or values.get("amount", 0) <= 0:
        return None
    try:
        with transaction.atomic():
            payment, created = Payment.objects.get_or_create(provider_reference=reference, defaults=values)
    except IntegrityError:
        return Payment.objects.filter(provider_reference=reference).first()
    if created and payment.user_id:
        from .tasks import issue_invoice

        issue_invoice.delay(payment.pk)
    return payment


def record_from_event(event):
    """Point d'entrée du webhook. Ne lève jamais d'erreur : le registre ne doit pas bloquer les autres traitements."""
    try:
        obj = event["data"]["object"]
        etype = event["type"]
        if etype in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
            if obj.get("mode") == "payment" and obj.get("payment_status") == "paid":
                return record(*_session_payment(obj))
        elif etype == "invoice.paid":
            return record(*_invoice_payment(obj))
        elif etype == "charge.refunded":
            from .services import record_refund

            intent = obj.get("payment_intent") or ""
            payment = Payment.objects.filter(payment_intent=intent).exclude(kind=Payment.Kind.REFUND).first() if intent else None
            if payment:
                total_refunded = _amount(obj.get("amount_refunded"))
                delta = total_refunded - payment.refunded_amount
                refunds = ((obj.get("refunds") or {}).get("data") or [])
                reference = refunds[0]["id"] if refunds else f"{obj.get('id')}-{total_refunded}"
                if delta > 0:
                    record_refund(payment, delta, reference)
                return payment
    except Exception:  # journalisé, jamais bloquant
        logger.exception("Registre des paiements : événement %s non inscrit", event.get("id"))
    return None
