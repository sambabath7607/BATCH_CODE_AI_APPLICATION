import logging

import stripe
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from accounts.security import needs_verification
from courses.models import Course

from . import access, ponts, services
from .models import Invoice, Order, Subscription, SubscriptionPlan, YoutubeBridge

logger = logging.getLogger(__name__)


def _subscriptions_page():
    """Page « Mes abonnements » de l'espace client (repli : la page des tarifs)."""
    return redirect(services._safe_url("dashboard:subscriptions", "/pricing/"))


def _payment_error(request, exc):
    logger.exception("Paiement impossible")
    if isinstance(exc, services.PaymentNotConfigured):
        messages.error(request, _("Le paiement en ligne n'est pas encore configuré. Contactez-nous pour finaliser votre achat."))
    else:
        messages.error(request, _("Le paiement n'a pas pu démarrer. Réessayez dans un instant."))


@login_required
@require_POST
def subscribe(request, slug):
    plan = get_object_or_404(SubscriptionPlan, slug=slug, is_active=True)
    if needs_verification(request.user):
        messages.error(request, _("Confirmez votre courriel avant de vous abonner."))
        return redirect("solutions:pricing")
    try:
        return redirect(services.start_subscription_checkout(request.user, plan))
    except ValueError as exc:
        messages.info(request, str(exc))
    except (services.PaymentNotConfigured, stripe.StripeError) as exc:
        _payment_error(request, exc)
    return redirect("solutions:pricing")


@login_required
def subscription_success(request):
    session_id = request.GET.get("session_id", "")
    local = None
    if session_id:
        try:
            local = services.sync_subscription_session(request.user, session_id)
        except (PermissionError, services.PaymentNotConfigured, stripe.StripeError):
            logger.warning("Synchronisation de l'abonnement reportée au webhook", exc_info=True)
    if local is not None and ponts.is_youtube_plan(local.plan):
        # YouTube Uploader : page « Votre accès Pro est actif » avec le lien vers le service (V4)
        return render(request, "billing/youtube_success.html", {
            "subscription": local, "bridge": YoutubeBridge.objects.filter(user=request.user).first()})
    messages.success(request, _("Merci ! Votre abonnement est en cours d'activation."))
    return _subscriptions_page()


@login_required
def checkout_success(request):
    session_id = request.GET.get("session_id", "")
    order = Order.objects.filter(user=request.user, stripe_session_id=session_id).first() if session_id else None
    if order is None:
        raise Http404
    try:
        order = services.confirm_order_session(order, session_id)
    except (services.PaymentNotConfigured, stripe.StripeError):
        logger.warning("Confirmation reportée au webhook", exc_info=True)
    return render(request, "billing/checkout_success.html", {"order": order})


@login_required
@require_POST
def subscription_cancel(request, pk):
    sub = get_object_or_404(Subscription, pk=pk, user=request.user)
    try:
        services.cancel_subscription(sub, at_period_end=True)
        messages.success(request, _("Votre abonnement prendra fin à la fin de la période payée."))
    except (services.PaymentNotConfigured, stripe.StripeError) as exc:
        _payment_error(request, exc)
    return _subscriptions_page()


@login_required
@require_POST
def subscription_resume(request, pk):
    sub = get_object_or_404(Subscription, pk=pk, user=request.user, cancel_at_period_end=True)
    try:
        services.resume_subscription(sub)
        messages.success(request, _("Votre abonnement continue."))
    except (services.PaymentNotConfigured, stripe.StripeError) as exc:
        _payment_error(request, exc)
    return _subscriptions_page()


@login_required
def invoice_pdf(request, number):
    """Facture PDF : seulement pour son propriétaire (ou l'équipe)."""
    invoice = get_object_or_404(Invoice.objects.select_related("payment"), number=number)
    if invoice.user_id != request.user.pk and not request.user.has_role("staff"):
        raise Http404
    if not invoice.pdf:
        from .invoices import attach_pdf

        attach_pdf(invoice)
    return FileResponse(invoice.pdf.open("rb"), as_attachment=True, filename=f"{invoice.number}.pdf", content_type="application/pdf")


@login_required
@require_POST
def academy_open(request, slug):
    """Abonnés « Academy tout inclus » : ouvre un cours sans l'acheter."""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if access.open_course(request.user, course) is None:
        messages.info(request, _("Abonnez-vous à Academy tout inclus pour ouvrir ce cours."))
        return redirect("solutions:pricing")
    return redirect("learning:course_home", slug=course.slug)
