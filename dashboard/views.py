"""Espace utilisateur (/dashboard/…) et espace client (/client/…). Toutes les pages exigent la connexion
et ne montrent que les données du compte connecté."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from automation.services import remaining_runs
from billing.models import Payment

from . import services


def _render(request, template, section, **context):
    context["section"] = section
    return render(request, template, context)


@login_required
def home(request):
    return _render(request, "dashboard/home.html", "home", data=services.overview(request.user))


@login_required
def profile(request):
    return redirect("accounts:profile")


@login_required
def security(request):
    return redirect("accounts:security")


@login_required
def billing(request):
    return _render(request, "dashboard/billing.html", "billing", payments=services.payments(request.user)[:50],
                   invoices=services.invoices(request.user)[:50])


@login_required
def orders(request):
    return _render(request, "dashboard/orders.html", "orders", orders=services.orders(request.user))


@login_required
def subscriptions(request):
    subs, membership = services.subscriptions(request.user)
    return _render(request, "dashboard/subscriptions.html", "subscriptions", subs=subs, membership=membership)


@login_required
def notifications(request):
    return redirect("notifications:list")


# ------------------------------------------------------------------ espace client

@login_required
def client_dashboard(request):
    products, packages, agents = services.client_products(request.user)
    return _render(request, "dashboard/client_dashboard.html", "client", data=services.overview(request.user), products=products,
                   packages=packages, agents=agents, runs_left=remaining_runs(request.user))


@login_required
def client_products(request):
    products, packages, agents = services.client_products(request.user)
    return _render(request, "dashboard/client_products.html", "client_products", products=products, packages=packages, agents=agents)


@login_required
def client_subscriptions(request):
    return subscriptions(request)


@login_required
def client_invoices(request):
    return _render(request, "dashboard/billing.html", "client_invoices", payments=services.payments(request.user)
                   .exclude(kind=Payment.Kind.REFUND)[:50], invoices=services.invoices(request.user)[:100])


@login_required
def client_support(request):
    return redirect("support:list")
