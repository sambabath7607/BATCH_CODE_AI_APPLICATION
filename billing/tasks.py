"""Tâches de fond du commerce : factures PDF, fin des abonnements, relances."""
from celery import shared_task
from django.utils import timezone


@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=3)
def issue_invoice(payment_id):
    """Crée la facture d'un paiement puis son PDF (hors de la requête du webhook)."""
    from .invoices import attach_pdf, create_invoice
    from .models import Payment

    payment = Payment.objects.select_related("user").filter(pk=payment_id).first()
    if payment is None:
        return None
    invoice = create_invoice(payment)
    if invoice and not invoice.pdf:
        attach_pdf(invoice)
    return invoice.number if invoice else None


@shared_task
def expire_ended_subscriptions():
    """Filet de sécurité si un webhook a été manqué : un abonnement annulé dont la période est finie devient inactif."""
    from .access import sync_academy_access
    from .models import Subscription

    ended = Subscription.objects.active().filter(cancel_at_period_end=True, current_period_end__lt=timezone.now())
    count = 0
    for sub in ended.select_related("user", "plan__product"):
        sub.status = Subscription.Status.CANCELED
        sub.canceled_at = timezone.now()
        sub.save(update_fields=["status", "canceled_at", "updated_at"])
        sync_academy_access(sub.user)
        if sub.plan.product_id:
            from .ponts import is_youtube_plan, notify_bridge

            if is_youtube_plan(sub.plan):
                notify_bridge(sub.user)
        count += 1
    return count


@shared_task
def retry_youtube_bridge(user_id, attempt):
    """Nouvel essai du pont YouTube Uploader (l'état est recalculé : jamais un vieil état)."""
    from accounts.models import User

    from .ponts import BridgeError, schedule_retry, send

    user = User.objects.filter(pk=user_id).first()
    if user is None:
        return None
    try:
        send(user)
    except BridgeError:
        schedule_retry(user_id, attempt)
        return False
    return True


@shared_task
def sync_youtube_bridges():
    """Rattrapage quotidien (O4) : renvoie l'état de tous les abonnements YouTube Uploader au service."""
    from .ponts import sync_all

    return sync_all()


@shared_task
def sync_subscriptions_from_stripe():
    """Synchronisation quotidienne : relit chez Stripe chaque abonnement actif (au cas où un webhook aurait été perdu)."""
    import stripe

    from .models import Subscription
    from .services import PaymentNotConfigured, _configure_stripe, apply_stripe_subscription

    try:
        _configure_stripe()
    except PaymentNotConfigured:
        return 0
    count = 0
    for sub in Subscription.objects.active().exclude(stripe_subscription_id=None)[:500]:
        try:
            apply_stripe_subscription(stripe.Subscription.retrieve(sub.stripe_subscription_id))
            count += 1
        except stripe.StripeError:
            continue
    return count
