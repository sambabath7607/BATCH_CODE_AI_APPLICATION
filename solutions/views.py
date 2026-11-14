import logging

import stripe
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from accounts.security import client_ip, rate_limited, too_many_requests_message
from billing.services import PaymentNotConfigured
from core.divisions import Division

from . import services
from .forms import QuoteRequestForm
from .models import ServicePackage

logger = logging.getLogger(__name__)


def home(request):
    """Solutions : les forfaits de services des quatre divisions."""
    return render(request, "solutions/solutions.html", {"groups": services.packages_by_division()})


def pricing(request):
    """Tarifs : abonnements (logiciels, agents, Academy) et forfaits de services."""
    plans = {g["division"].code: g["plans"] for g in services.plans_by_division()}
    sections = [{"division": g["division"], "plans": plans.get(g["division"].code, []), "packages": g["packages"]}
                for g in services.packages_by_division()]
    return render(request, "solutions/pricing.html", {"sections": [s for s in sections if s["plans"] or s["packages"]]})


def package_detail(request, slug):
    package = get_object_or_404(ServicePackage, slug=slug, is_active=True)
    return render(request, "solutions/package_detail.html", {"package": package})


@login_required
@require_POST
def book_package(request, slug):
    package = get_object_or_404(ServicePackage, slug=slug, is_active=True)
    quote_url = f"{reverse('solutions:quote')}?forfait={package.slug}"
    try:
        return redirect(services.book_package(request.user, package))
    except ValueError as exc:
        messages.info(request, str(exc))
    except (PaymentNotConfigured, stripe.StripeError):
        logger.exception("Réservation du forfait %s impossible", package.slug)
        messages.error(request, _("Le paiement en ligne n'est pas disponible pour le moment. Envoyez-nous une demande de devis."))
    return redirect(quote_url)


def quote(request):
    initial = {}
    division = request.GET.get("division", "")
    if division in Division.values:
        initial["division"] = division
    package = ServicePackage.objects.filter(slug=request.GET.get("forfait", ""), is_active=True).first()
    if package:
        initial.update(package=package, division=package.division)
    if request.user.is_authenticated:
        initial.update(name=request.user.get_full_name() or request.user.username, email=request.user.email)
    form = QuoteRequestForm(request.POST or None, initial=initial)
    if request.method == "POST":
        if rate_limited("quote", client_ip(request)):
            messages.error(request, too_many_requests_message())
        elif form.is_valid():
            services.submit_quote(form, request.user, request)
            return render(request, "solutions/quote_sent.html")
    return render(request, "solutions/quote.html", {"form": form, "package": package})
