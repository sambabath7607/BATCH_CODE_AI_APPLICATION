from django.utils.translation import gettext
import logging

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from courses.access import is_enrolled
from courses.models import Course

from accounts.security import needs_verification
from learning.models import LearningPath

from . import installments
from .models import Coupon, Order, RefundRequest, Wishlist
from .services import (
    PaymentNotConfigured,
    TeacherRequired,
    confirm_session,
    construct_webhook_event,
    create_checkout_session,
    create_order,
    fulfill_order,
    refund_eligibility,
    request_refund,
)

logger = logging.getLogger(__name__)


def membership_service_handle(event):
    from .membership import handle_event

    return handle_event(event)


@require_POST
def buy(request, course_id):
    """Achat direct d'une formation : pas de panier, on passe tout de suite au paiement."""
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    if not request.user.is_authenticated:
        messages.info(request, gettext("Connectez-vous ou créez un compte pour acheter cette formation."))
        return redirect(f"{reverse('login')}?next={course.get_absolute_url()}")
    if course.instructor_id == request.user.id:
        messages.error(request, gettext("Vous ne pouvez pas acheter votre propre cours."))
        return redirect(course)
    if is_enrolled(request.user, course):
        messages.info(request, gettext("Vous êtes déjà inscrit à cette formation."))
        return redirect("learning:course_home", slug=course.slug)

    if not course.is_free and needs_verification(request.user):
        messages.error(request, gettext("Confirmez votre courriel avant d'acheter : un lien vous a été envoyé à l'inscription."))
        return redirect(course)
    coupon = None
    code = request.POST.get("coupon", "").strip().upper()
    if code:
        coupon = Coupon.objects.filter(code=code).first()
        problem = gettext("Ce code promo n'existe pas.") if coupon is None else coupon.problem_for([course])
        if problem:
            messages.error(request, problem)
            return redirect(course)
    installments = None
    if request.POST.get("installments", "").isdigit() and int(request.POST["installments"]) > 1:
        installments = int(request.POST["installments"])
    try:
        order = create_order(request.user, [course], coupon=coupon, teachers={course.pk: request.POST.get("teacher")},
                             installments=installments)
    except (TeacherRequired, ValueError) as exc:
        messages.error(request, str(exc))
        return redirect(course)
    if order is None:
        return redirect("learning:course_home", slug=course.slug)
    return _pay(request, order, course.get_absolute_url(), redirect_free=("learning:course_home", {"slug": course.slug}))


@require_POST
def buy_path(request, slug):
    """Achat d'un parcours complet : une commande avec un cours par ligne, au prix du lot."""
    path = get_object_or_404(LearningPath, slug=slug, is_published=True)
    if not request.user.is_authenticated:
        messages.info(request, gettext("Connectez-vous ou créez un compte pour acheter ce parcours."))
        return redirect(f"{reverse('login')}?next={path.get_absolute_url()}")
    if needs_verification(request.user):
        messages.error(request, gettext("Confirmez votre courriel avant d'acheter : un lien vous a été envoyé à l'inscription."))
        return redirect(path)
    courses = path.ordered_courses
    teachers = {c.pk: request.POST.get(f"teacher_{c.pk}") for c in courses}
    try:
        order = create_order(request.user, courses, path=path, teachers=teachers)
    except TeacherRequired as exc:
        messages.error(request, str(exc))
        return redirect(path)
    if order is None:
        messages.info(request, gettext("Vous avez déjà accès à tous les cours de ce parcours."))
        return redirect("learning:my_courses")
    return _pay(request, order, path.get_absolute_url(), redirect_free=("learning:my_courses", {}))


def _pay(request, order, back_url, redirect_free):
    if order.total <= 0:
        fulfill_order(order)
        messages.success(request, gettext("Inscription confirmée. Bon apprentissage!"))
        return redirect(redirect_free[0], **redirect_free[1])
    try:
        session = create_checkout_session(order, cancel_url=back_url)
    except PaymentNotConfigured as exc:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        messages.error(request, str(exc))
        return redirect(back_url)
    except stripe.StripeError:
        logger.exception("Échec de création de la session Stripe pour la commande %s", order.pk)
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        messages.error(request, gettext("Le service de paiement est indisponible. Réessayez dans un instant."))
        return redirect(back_url)
    return redirect(session.url)


@login_required
def checkout_success(request):
    session_id = request.GET.get("session_id", "")
    order = get_object_or_404(Order, stripe_session_id=session_id, user=request.user) if session_id else None
    if order is None:
        return redirect("courses:list")
    try:
        order = confirm_session(order)
    except (PaymentNotConfigured, stripe.StripeError):
        logger.exception("Impossible de vérifier la session Stripe de la commande %s", order.pk)
    if order.status == Order.Status.PAID and order.kind == Order.Kind.GIFT:
        messages.success(request, gettext("Paiement reçu. Voici votre cadeau à transmettre."))
        return redirect("marketplace:gift_detail", order_id=order.pk)
    if order.status == Order.Status.PAID and order.kind == Order.Kind.LICENSE:
        messages.success(request, gettext("Paiement reçu. Distribuez vos places."))
        return redirect("marketplace:license_manage", pk=order.license.pk)
    if order.status == Order.Status.PAID:
        messages.success(request, gettext("Paiement reçu. Bon apprentissage!"))
        return redirect("learning:my_courses")
    messages.info(request, gettext("Votre paiement est en cours de confirmation. Vos cours apparaîtront sous peu."))
    return redirect("marketplace:orders")


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Reçoit les événements Stripe. L'authenticité est vérifiée par la signature."""
    try:
        event = construct_webhook_event(request.body, request.META.get("HTTP_STRIPE_SIGNATURE", ""))
    except PaymentNotConfigured:
        return HttpResponse(status=503)
    except (ValueError, stripe.SignatureVerificationError):
        return HttpResponseBadRequest("signature invalide")
    from billing.ledger import record_from_event  # registre de tous les paiements (tableau des revenus)
    from billing.webhooks import handle_event as billing_handle_event  # commerce de la plateforme
    from cohortes.services import traiter_evenement_stripe   # sessions de formation (paiement d'une place)
    record_from_event(event)
    if billing_handle_event(event):
        return HttpResponse(status=200)
    if traiter_evenement_stripe(event):
        return HttpResponse(status=200)
    if membership_service_handle(event):
        return HttpResponse(status=200)
    if installments.handle_event(event) and event["type"] != "checkout.session.completed":
        return HttpResponse(status=200)
    if event["type"] in {"checkout.session.completed", "checkout.session.async_payment_succeeded"}:
        session = event["data"]["object"]
        if session.get("payment_status") == "paid":
            order = Order.objects.filter(pk=(session.get("metadata") or {}).get("order_id")).first()
            if order and order.stripe_session_id == session.get("id"):
                fulfill_order(order)
    return HttpResponse(status=200)


@login_required
def order_list(request):
    orders = list(request.user.orders.prefetch_related("items__course", "refund_requests"))
    for order in orders:
        order.can_refund = order.status == Order.Status.PAID and order.total > 0 and not any(
            r.status == RefundRequest.Status.PENDING for r in order.refund_requests.all()
        )
        order.refund_auto = refund_eligibility(order)[0] if order.can_refund else False
        order.plan = getattr(order, "installment_plan", None)
        order.pending_refund = any(r.status == RefundRequest.Status.PENDING for r in order.refund_requests.all())
    return render(request, "marketplace/orders.html", {"orders": orders, "window": settings.REFUND_WINDOW_DAYS})


@login_required
def order_invoice(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__course"), pk=pk, user=request.user)
    return render(request, "marketplace/invoice.html", {"order": order, "tax_numbers": settings.TAX_NUMBERS})


@login_required
@require_POST
def refund_request(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    try:
        req = request_refund(order, request.user, request.POST.get("reason", ""))
    except ValueError as exc:
        messages.error(request, str(exc))
    except (PaymentNotConfigured, stripe.StripeError):
        logger.exception("Remboursement impossible pour la commande %s", order.pk)
        messages.error(request, gettext("Le remboursement n'a pas pu être effectué pour l'instant. Réessayez plus tard ou contactez-nous."))
    else:
        if req.status == RefundRequest.Status.APPROVED:
            messages.success(request, gettext("Remboursement accepté. L'accès aux cours est retiré."))
        else:
            messages.info(request, gettext("Demande envoyée : un administrateur l'examinera."))
    return redirect("marketplace:orders")


@login_required
@require_POST
def wishlist_toggle(request, course_id):
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    obj, created = Wishlist.objects.get_or_create(user=request.user, course=course)
    if not created:
        obj.delete()
    return redirect(request.POST.get("next") if request.POST.get("next", "").startswith("/") else course.get_absolute_url())


@login_required
def wishlist(request):
    items = request.user.wishlist.select_related("course", "course__instructor", "course__category")
    return render(request, "marketplace/wishlist.html", {"items": items})


# ----------------------------------------------- versements aux professeurs (Stripe Connect)

from accounts.permissions import instructor_required  # noqa: E402

from . import connect  # noqa: E402


@instructor_required
def payouts_page(request):
    user = request.user
    error = ""
    if user.stripe_account_id and not user.stripe_payouts_enabled:
        try:
            connect.sync_account(user)
        except (PaymentNotConfigured, stripe.StripeError):
            error = gettext("Impossible de lire l'état de votre compte Stripe pour le moment.")
    return render(request, "marketplace/payouts.html", {
        "countries": settings.CONNECT_COUNTRIES, "hold_days": settings.PAYOUT_HOLD_DAYS, "error": error,
        "configured": bool(settings.STRIPE_SECRET_KEY),
    })


@instructor_required
@require_POST
def connect_start(request):
    country = request.POST.get("country", settings.CONNECT_COUNTRIES[0] if settings.CONNECT_COUNTRIES else "CA")
    try:
        return redirect(connect.start_onboarding(request.user, country))
    except ValueError as exc:
        messages.error(request, str(exc))
    except PaymentNotConfigured as exc:
        messages.error(request, str(exc))
    except stripe.StripeError as exc:
        logger.exception("Inscription Connect impossible pour %s", request.user.pk)
        messages.error(request, getattr(exc, "user_message", None) or gettext("Stripe a refusé la création du compte. Vérifiez le pays choisi."))
    return redirect("marketplace:payouts")


@instructor_required
def connect_return(request):
    try:
        if connect.sync_account(request.user):
            messages.success(request, gettext("Compte Stripe configuré : vos prochaines ventes vous seront virées."))
        else:
            messages.info(request, gettext("Inscription Stripe pas encore terminée. Reprenez-la quand vous voulez."))
    except (PaymentNotConfigured, stripe.StripeError):
        messages.error(request, gettext("Impossible de vérifier votre compte Stripe pour le moment."))
    return redirect("marketplace:payouts")


@instructor_required
def connect_refresh(request):
    """Stripe renvoie ici quand le lien d'inscription a expiré : on en génère un nouveau."""
    try:
        return redirect(connect.start_onboarding(request.user, settings.CONNECT_COUNTRIES[0]))
    except (ValueError, PaymentNotConfigured, stripe.StripeError):
        messages.error(request, gettext("Le lien a expiré. Recommencez depuis cette page."))
        return redirect("marketplace:payouts")


@instructor_required
@require_POST
def connect_dashboard(request):
    if not request.user.stripe_account_id:
        return redirect("marketplace:payouts")
    try:
        return redirect(connect.dashboard_link(request.user))
    except (PaymentNotConfigured, stripe.StripeError):
        messages.error(request, gettext("Impossible d'ouvrir votre tableau Stripe pour le moment."))
        return redirect("marketplace:payouts")


# ----------------------------------------------------- abonnement « Notions de base »

from . import membership as membership_service  # noqa: E402
from .models import Membership  # noqa: E402


def membership_page(request):
    mem = Membership.objects.filter(user=request.user).first() if request.user.is_authenticated else None
    return render(request, "marketplace/membership.html", {
        "courses": membership_service.included_courses(), "membership": mem,
        "price": settings.SUBSCRIPTION_PRICE, "tax_rates": settings.TAX_RATES,
        "active": bool(mem and mem.is_active),
    })


@login_required
@require_POST
def membership_start(request):
    if needs_verification(request.user):
        messages.error(request, gettext("Confirmez votre courriel avant de vous abonner."))
        return redirect("marketplace:membership")
    if membership_service.has_active_membership(request.user):
        return redirect("marketplace:membership")
    try:
        return redirect(membership_service.start_checkout(request.user).url)
    except PaymentNotConfigured as exc:
        messages.error(request, str(exc))
    except stripe.StripeError:
        logger.exception("Abonnement : session Stripe impossible pour %s", request.user.pk)
        messages.error(request, gettext("Le service de paiement est indisponible. Réessayez dans un instant."))
    return redirect("marketplace:membership")


@login_required
def membership_success(request):
    try:
        mem = membership_service.sync_from_session(request.user, request.GET.get("session_id", ""))
    except (PermissionError, PaymentNotConfigured, stripe.StripeError):
        logger.exception("Abonnement : confirmation impossible pour %s", request.user.pk)
        mem = None
    if mem and mem.is_active:
        messages.success(request, gettext("Abonnement activé. Bon apprentissage!"))
    else:
        messages.info(request, gettext("Votre paiement est en cours de confirmation."))
    return redirect("marketplace:membership")


@login_required
@require_POST
def membership_cancel(request):
    if not Membership.objects.filter(user=request.user).exists():
        return redirect("marketplace:membership")
    cancel = request.POST.get("action") != "resume"
    try:
        membership_service.set_cancel(request.user, cancel)
    except (PaymentNotConfigured, stripe.StripeError):
        messages.error(request, gettext("Action impossible pour le moment. Réessayez dans un instant."))
    else:
        messages.success(request, gettext("L'abonnement s'arrêtera à la fin de la période payée.") if cancel else "Abonnement reconduit.")
    return redirect("marketplace:membership")


@login_required
@require_POST
def membership_open_course(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True, in_subscription=True)
    enrollment = membership_service.start_included_course(request.user, course)
    if enrollment is None:
        messages.info(request, gettext("Abonnez-vous pour suivre ce cours."))
        return redirect("marketplace:membership")
    return redirect("learning:course_home", slug=course.slug)
