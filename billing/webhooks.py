"""Événements Stripe du commerce de la plateforme.

Sécurité : la signature de chaque événement est vérifiée AVANT d'arriver ici
(marketplace.views.stripe_webhook → stripe.Webhook.construct_event avec STRIPE_WEBHOOK_SECRET).
Idempotence : fulfill_order ne confirme qu'une fois ; le registre des paiements a une référence unique ;
l'abonnement local est identifié par son identifiant Stripe.
"""
from .models import Order
from .services import apply_stripe_subscription, fulfill_order

SUBSCRIPTION_EVENTS = {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}


def handle_event(event):
    """Traite l'événement s'il concerne le commerce de la plateforme. Renvoie True s'il est consommé."""
    obj = event["data"]["object"]
    meta = obj.get("metadata") or {}
    etype = event["type"]
    if etype in ("checkout.session.completed", "checkout.session.async_payment_succeeded") and meta.get("kind") == "billing_order":
        if obj.get("payment_status") == "paid":
            order = Order.objects.filter(pk=meta.get("order_id"), stripe_session_id=obj.get("id")).first()
            if order:
                intent = obj.get("payment_intent")
                fulfill_order(order, intent if isinstance(intent, str) else "")
        return True
    if etype == "checkout.session.completed" and meta.get("kind") == "billing_subscription":
        sub = obj.get("subscription")
        if sub and not isinstance(sub, str):
            apply_stripe_subscription(sub)
        return True  # l'abonnement arrive aussi par customer.subscription.created
    if etype in SUBSCRIPTION_EVENTS and meta.get("kind") == "billing_subscription":
        if etype == "customer.subscription.deleted":
            obj = {**obj, "status": "canceled"}
        apply_stripe_subscription(obj)
        return True
    if etype == "checkout.session.expired" and meta.get("kind") == "billing_order":
        Order.objects.filter(pk=meta.get("order_id"), status=Order.Status.PENDING).update(status=Order.Status.CANCELED)
        return True
    return False
