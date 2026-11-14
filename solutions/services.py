"""Forfaits et devis : réservation d'un forfait par acompte, enregistrement et suivi des demandes de devis."""
from django.conf import settings
from django.db.models import Sum
from django.urls import reverse

from billing.models import Order, SubscriptionPlan
from billing.services import create_order, start_order_checkout
from core.divisions import Division, all_divisions
from core.services import audit
from core.tasks import send_email_task

from .models import QuoteRequest, ServicePackage


def packages_by_division():
    packages = list(ServicePackage.objects.filter(is_active=True))
    return [{"division": d, "packages": [p for p in packages if p.division == d.code]} for d in all_divisions()]


def plans_by_division():
    plans = list(SubscriptionPlan.objects.filter(is_active=True).select_related("product"))
    return [{"division": d, "plans": [p for p in plans if p.division == d.code]} for d in all_divisions()]


def book_package(user, package):
    """Réserve un forfait : commande d'acompte puis paiement Stripe. Renvoie l'adresse de paiement."""
    if not package.can_book_online:
        raise ValueError("Ce forfait se réserve sur devis.")
    order = create_order(user, [(package, f"Acompte {package.deposit_percent} % · {package.name}", package.deposit_amount, 1)],
                         kind=Order.Kind.DEPOSIT, note=f"Forfait {package.name} ({package.price} $)")
    audit("solutions.package.booking_started", actor=user, target=package, order=order.pk)
    return start_order_checkout(order, cancel_path=package.get_absolute_url(), division=package.division)


def submit_quote(form, user=None, request=None):
    quote = form.save(commit=False)
    if user is not None and user.is_authenticated:
        quote.user = user
    if quote.package and not quote.division:
        quote.division = quote.package.division
    quote.save()
    division = dict(Division.choices).get(quote.division, "—")
    body = (f"Nouvelle demande de devis ({division})\n\n{quote.name} <{quote.email}> {quote.company} {quote.phone}\n"
            f"Forfait : {quote.package or 'sur mesure'} · Budget : {quote.get_budget_display() or '—'}\n\n{quote.message}\n\n"
            f"{settings.SITE_URL}{reverse('admin:solutions_quoterequest_change', args=[quote.pk])}")
    if settings.SALES_EMAIL:
        send_email_task.delay(f"[Batch Code IA] Devis : {quote.name}", body, [settings.SALES_EMAIL])
    audit("solutions.quote.created", actor=quote.user, target=quote, request=request)
    from billing.services import _emit

    _emit("solutions.quote.created", {"name": quote.name, "email": quote.email, "company": quote.company,
                                      "division": quote.division, "budget": quote.budget, "message": quote.message[:1000]}, quote.user)
    return quote


def pipeline_value():
    """Valeur estimée des devis en cours (tableau des revenus)."""
    open_statuses = [QuoteRequest.Status.NEW, QuoteRequest.Status.CONTACTED, QuoteRequest.Status.PROPOSAL]
    return QuoteRequest.objects.filter(status__in=open_statuses).aggregate(total=Sum("estimated_value"))["total"] or 0
