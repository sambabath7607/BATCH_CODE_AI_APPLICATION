"""Stripe Connect (comptes Express) : inscription des professeurs et virements de leurs parts.

Principe : l'étudiant paie la plateforme ; une fois le délai de remboursement passé, la part de
chaque professeur lui est virée (transfert Stripe) — jamais avant, pour ne pas avoir à reprendre
de l'argent déjà versé.
"""
from django.utils.translation import gettext
import logging
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

import stripe
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.urls import reverse
from django.utils import timezone

from notifications.services import Msg, notify

from .models import Order, OrderItemShare, RefundRequest, ShareTransfer
from .services import _configure_stripe

logger = logging.getLogger(__name__)
CENT = Decimal("0.01")


def _cents(amount):
    return int((Decimal(amount) * 100).to_integral_value(rounding=ROUND_HALF_UP))


def start_onboarding(user, country):
    """Crée le compte Express du professeur (une seule fois) et retourne l'URL d'inscription Stripe."""
    _configure_stripe()
    if country not in settings.CONNECT_COUNTRIES:
        raise ValueError(gettext("Pays non pris en charge."))
    if not user.stripe_account_id:
        account = stripe.Account.create(
            type="express", country=country, email=user.email,
            capabilities={"transfers": {"requested": True}},
            business_type="individual", metadata={"user_id": str(user.pk)},
        )
        user.stripe_account_id = account.id
        user.save(update_fields=["stripe_account_id"])
    link = stripe.AccountLink.create(
        account=user.stripe_account_id, type="account_onboarding",
        refresh_url=settings.SITE_URL + reverse("marketplace:connect_refresh"),
        return_url=settings.SITE_URL + reverse("marketplace:connect_return"),
    )
    return link.url


def sync_account(user):
    """Relit l'état du compte chez Stripe. Retourne True si les versements sont actifs."""
    if not user.stripe_account_id:
        return False
    _configure_stripe()
    account = stripe.Account.retrieve(user.stripe_account_id)
    enabled = bool(account.get("details_submitted") and account.get("payouts_enabled") and
                   (account.get("capabilities") or {}).get("transfers") == "active")
    if enabled != user.stripe_payouts_enabled:
        user.stripe_payouts_enabled = enabled
        user.save(update_fields=["stripe_payouts_enabled"])
        if enabled:
            notify(user, Msg("Versements activés"), Msg("Vos prochaines ventes seront virées sur votre compte Stripe."),
                   url="/professeur/paiements/")
    return enabled


def dashboard_link(user):
    _configure_stripe()
    return stripe.Account.create_login_link(user.stripe_account_id).url


def releasable_fraction(order):
    """Part de la commande déjà encaissée (1 sauf paiement en mensualités)."""
    plan = getattr(order, "installment_plan", None)
    if plan is None:
        return Decimal("1")
    return Decimal(plan.paid_count) / Decimal(plan.total_count)


def pay_instructors(now=None, dry_run=False):
    """Vire les parts échues. Retourne (nombre de virements, montant total). Rejouable sans danger."""
    now = now or timezone.now()
    cutoff = now - timedelta(days=settings.PAYOUT_HOLD_DAYS)
    shares = (
        OrderItemShare.objects.filter(
            item__order__status=Order.Status.PAID, item__order__paid_at__lte=cutoff,
            teacher__stripe_payouts_enabled=True,
        )
        .exclude(item__order__refund_requests__status=RefundRequest.Status.PENDING)
        .select_related("teacher", "item__order", "item__course").distinct()
    )
    count, total = 0, Decimal("0.00")
    for share in shares:
        order = share.item.order
        due = (share.amount * releasable_fraction(order)).quantize(CENT, rounding=ROUND_HALF_UP) - share.transferred
        if due < Decimal("0.50"):
            continue
        if dry_run:
            count, total = count + 1, total + due
            continue
        _configure_stripe()
        try:
            transfer = stripe.Transfer.create(
                amount=_cents(due), currency=order.currency, destination=share.teacher.stripe_account_id,
                transfer_group=order.number, description=f"{order.number} · {share.item.course.title}",
                metadata={"share_id": str(share.pk), "order": order.number},
                idempotency_key=f"share-{share.pk}-{share.transferred}-{_cents(due)}",
            )
        except stripe.StripeError:
            logger.exception("Virement impossible pour la part %s", share.pk)
            continue
        with transaction.atomic():
            ShareTransfer.objects.create(share=share, stripe_transfer_id=transfer.id, amount=due)
            OrderItemShare.objects.filter(pk=share.pk).update(transferred=F("transferred") + due)
        notify(share.teacher, Msg("Versement envoyé"), Msg("%(due)s $ pour « %(title)s » (%(number)s).", due=due, title=share.item.course.title, number=order.number),
               url="/professeur/revenus/")
        count, total = count + 1, total + due
    return count, total


def reverse_transfers(order):
    """Après un remboursement : reprend ce qui avait déjà été viré aux professeurs. Retourne les échecs."""
    failures = []
    for transfer in ShareTransfer.objects.filter(share__item__order=order, reversed=False).select_related("share__teacher"):
        try:
            _configure_stripe()
            stripe.Transfer.create_reversal(transfer.stripe_transfer_id, amount=_cents(transfer.amount))
        except stripe.StripeError:
            logger.exception("Reprise impossible du virement %s", transfer.stripe_transfer_id)
            failures.append(transfer)
            continue
        transfer.reversed = True
        transfer.save(update_fields=["reversed"])
        OrderItemShare.objects.filter(pk=transfer.share_id).update(transferred=F("transferred") - transfer.amount)
    return failures
