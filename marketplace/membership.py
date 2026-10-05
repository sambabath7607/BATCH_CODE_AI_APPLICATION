"""Abonnement mensuel « Notions de base » : accès aux cours marqués « inclus », sans achat individuel."""
from django.utils.translation import gettext
import logging
from datetime import datetime, timezone as dt_timezone
from decimal import ROUND_HALF_UP

import stripe
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from courses.models import Course
from learning.models import Enrollment
from notifications.services import Msg, notify

from .models import Membership
from .services import _configure_stripe, compute_tax

logger = logging.getLogger(__name__)
ACTIVE = ("active", "trialing")


def has_active_membership(user):
    return user.is_authenticated and Membership.objects.filter(user=user, status__in=ACTIVE).exists()


def included_courses():
    return Course.objects.filter(is_published=True, in_subscription=True).select_related("instructor", "category")


def start_checkout(user):
    _configure_stripe()
    cents = int((settings.SUBSCRIPTION_PRICE * 100).to_integral_value(rounding=ROUND_HALF_UP))
    items = [{"quantity": 1, "price_data": {
        "currency": settings.CURRENCY, "unit_amount": cents, "recurring": {"interval": "month"},
        "product_data": {"name": gettext("Abonnement Notions de base")},
    }}]
    tax, detail = compute_tax(settings.SUBSCRIPTION_PRICE)
    if tax > 0:
        items.append({"quantity": 1, "price_data": {
            "currency": settings.CURRENCY, "unit_amount": int((tax * 100).to_integral_value()), "recurring": {"interval": "month"},
            "product_data": {"name": "Taxes (" + ", ".join(detail) + ")"},
        }})
    return stripe.checkout.Session.create(
        mode="subscription", line_items=items, customer_email=user.email or None,
        client_reference_id=f"membership-{user.pk}",
        metadata={"kind": "membership", "user_id": str(user.pk)},
        subscription_data={"metadata": {"kind": "membership", "user_id": str(user.pk)}},
        success_url=f"{settings.SITE_URL}{reverse('marketplace:membership_success')}?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.SITE_URL}{reverse('marketplace:membership')}",
    )


def _period_end(sub):
    ts = sub.get("current_period_end")
    if ts is None:  # nouvelles versions de l'API : la date est sur les lignes de l'abonnement
        items = (sub.get("items") or {}).get("data") or []
        ts = items[0].get("current_period_end") if items else None
    return datetime.fromtimestamp(ts, tz=dt_timezone.utc) if ts else None


def apply_subscription(user, sub):
    """Met le miroir local à jour d'après l'abonnement Stripe, et ouvre ou ferme les accès."""
    membership, _ = Membership.objects.get_or_create(user=user, defaults={"stripe_subscription_id": sub["id"]})
    was_active = membership.is_active
    membership.stripe_subscription_id = sub["id"]
    membership.status = sub.get("status", membership.status)
    membership.cancel_at_period_end = bool(sub.get("cancel_at_period_end"))
    membership.current_period_end = _period_end(sub) or membership.current_period_end
    membership.save()
    if membership.is_active:
        # retour d'un ancien abonné : ses accès et sa progression reviennent
        Enrollment.all_objects.filter(user=user, via_membership=True, expired_at__isnull=False).update(expired_at=None)
        if not was_active:
            notify(user, Msg("Abonnement actif"), Msg("Les cours « Notions de base » sont ouverts."), url="/abonnement/")
    else:
        expire_membership_access(user)
    return membership


def expire_membership_access(user):
    count = Enrollment.objects.filter(user=user, via_membership=True).update(expired_at=timezone.now())
    if count:
        notify(user, Msg("Abonnement terminé"), Msg("Votre progression est conservée si vous vous réabonnez."), url="/abonnement/", email=True)


def handle_event(event):
    obj = event["data"]["object"]
    if event["type"] not in {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}:
        return False
    meta = obj.get("metadata") or {}
    if meta.get("kind") != "membership":
        return False
    from django.contrib.auth import get_user_model

    user = get_user_model().objects.filter(pk=meta.get("user_id")).first()
    if user is None:
        return True
    if event["type"] == "customer.subscription.deleted":
        obj = {**obj, "status": "canceled"}
    apply_subscription(user, obj)
    return True


def sync_from_session(user, session_id):
    _configure_stripe()
    session = stripe.checkout.Session.retrieve(session_id, expand=["subscription"])
    if (session.get("metadata") or {}).get("user_id") != str(user.pk):
        raise PermissionError(gettext("Cette session n'est pas la vôtre."))
    sub = session.get("subscription")
    if session.get("payment_status") == "paid" and sub and not isinstance(sub, str):
        return apply_subscription(user, sub)
    return None


def set_cancel(user, cancel):
    membership = Membership.objects.get(user=user)
    _configure_stripe()
    stripe.Subscription.modify(membership.stripe_subscription_id, cancel_at_period_end=cancel)
    membership.cancel_at_period_end = cancel
    membership.save(update_fields=["cancel_at_period_end"])


def start_included_course(user, course):
    """Ouvre un cours inclus pour un abonné (ou rouvre un accès expiré). Retourne l'inscription."""
    if not (course.in_subscription and course.is_published and has_active_membership(user)):
        return None
    enrollment, created = Enrollment.all_objects.get_or_create(
        user=user, course=course, defaults={"via_membership": True}
    )
    if not created and enrollment.expired_at and enrollment.via_membership:
        enrollment.expired_at = None
        enrollment.save(update_fields=["expired_at"])
    return enrollment if enrollment.expired_at is None else None
