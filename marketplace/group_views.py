from django.utils.translation import gettext
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.security import needs_verification
from courses.models import Course, course_teachers

from . import groups
from .models import Gift, License, LicenseSeat, Order
from .views import _pay

logger = logging.getLogger(__name__)
KINDS = {"cadeau": Order.Kind.GIFT, "equipe": Order.Kind.LICENSE}


@login_required
def group_buy(request, kind, course_id):
    """Formulaire d'achat d'un cadeau (`cadeau`) ou d'une licence d'équipe (`equipe`)."""
    order_kind = KINDS.get(kind)
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    if order_kind is None or course.is_free:
        return redirect(course)
    teachers = course_teachers(course)
    ctx = {"course": course, "kind": kind, "teachers": teachers, "post": request.POST}
    if request.method == "POST":
        if needs_verification(request.user):
            messages.error(request, gettext("Confirmez votre courriel avant d'acheter : un lien vous a été envoyé à l'inscription."))
            return redirect(course)
        try:
            seats = int(request.POST.get("seats") or 1)
        except ValueError:
            seats = 0
        email = request.POST.get("recipient_email", "").strip()
        try:
            if email:
                validate_email(email)
        except ValidationError:
            messages.error(request, gettext("Ce courriel n'est pas valide."))
            return render(request, "marketplace/group_buy.html", ctx)
        try:
            order = groups.create_group_order(
                request.user, course, order_kind, teacher_id=request.POST.get("teacher"), seats=seats,
                recipient_name=request.POST.get("recipient_name", ""), recipient_email=email,
                message=request.POST.get("message", ""), team_name=request.POST.get("team_name", ""),
            )
        except groups.GroupError as exc:
            messages.error(request, str(exc))
            return render(request, "marketplace/group_buy.html", ctx)
        return _pay(request, order, request.path, redirect_free=("marketplace:orders", {}))
    seats = 5
    ctx["quote"] = groups.quote(course, seats, order_kind)
    ctx["discounts"] = settings.LICENSE_DISCOUNTS
    return render(request, "marketplace/group_buy.html", ctx)


@login_required
def gift_detail(request, order_id):
    """Page du payeur : lien et code du cadeau à transmettre."""
    gift = get_object_or_404(Gift.objects.select_related("order", "course"), order_id=order_id, order__user=request.user)
    return render(request, "marketplace/gift_detail.html", {
        "gift": gift, "url": request.build_absolute_uri(reverse("marketplace:gift_redeem", args=[gift.code])),
    })


@login_required
def gift_redeem(request, code):
    gift = Gift.objects.select_related("order", "course", "teacher").filter(code=code).first()
    if gift is None:
        return render(request, "marketplace/redeem.html", {"error": "Ce code cadeau n'existe pas."}, status=404)
    if request.method == "POST":
        try:
            groups.redeem_gift(request.user, code)
        except groups.GroupError as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, gettext("Cadeau activé. Bon apprentissage!"))
            return redirect("learning:course_home", slug=gift.course.slug)
        return redirect(request.path)
    state = _state(gift.order, gift.redeemed_at)
    return render(request, "marketplace/redeem.html", {
        "course": gift.course, "teacher": gift.teacher, "giver": gift.order.user, "message": gift.message,
        "state": state, "kind": "gift",
    })


@login_required
def seat_redeem(request, token):
    seat = LicenseSeat.objects.select_related("license", "license__order", "license__course",
                                               "license__teacher", "license__owner").filter(token=token).first()
    if seat is None:
        return render(request, "marketplace/redeem.html", {"error": "Cette invitation n'existe pas."}, status=404)
    lic = seat.license
    if request.method == "POST":
        try:
            groups.redeem_seat(request.user, token)
        except groups.GroupError as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, gettext("Place activée. Bon apprentissage!"))
            return redirect("learning:course_home", slug=lic.course.slug)
        return redirect(request.path)
    return render(request, "marketplace/redeem.html", {
        "course": lic.course, "teacher": lic.teacher, "giver": lic.owner, "team": lic.team_name,
        "state": _state(lic.order, seat.redeemed_at), "kind": "seat",
    })


def _state(order, redeemed_at):
    if order.status != Order.Status.PAID:
        return "invalid"
    return "used" if redeemed_at else "open"


@login_required
def license_list(request):
    return render(request, "marketplace/licenses.html", {
        "licenses": License.objects.filter(owner=request.user, order__status=Order.Status.PAID).select_related("course"),
    })


@login_required
def license_manage(request, pk):
    lic = get_object_or_404(License.objects.select_related("course", "order", "teacher"), pk=pk, owner=request.user)
    seats = _seat_rows(lic)
    for seat in seats:
        seat.link = request.build_absolute_uri(reverse("marketplace:seat_redeem", args=[seat.token]))
    active = [s for s in seats if s.redeemed_at]
    return render(request, "marketplace/license_manage.html", {
        "lic": lic, "seats": seats, "used": len(active),
        "usable": lic.order.status == Order.Status.PAID,
        "average": round(sum(s.percent for s in active) / len(active)) if active else 0,
        "finished": sum(1 for s in active if s.done),
    })


def _seat_rows(lic):
    """Places avec la progression réelle de chaque membre (inscription liée à la place)."""
    from learning.models import LessonProgress
    from learning.services import progress_percent

    seats = list(lic.seats_list.select_related("user", "enrollment"))
    for seat in seats:
        seat.percent, seat.done, seat.last_seen, seat.minutes = 0, False, None, 0
        enrollment = seat.enrollment
        if enrollment is not None:
            seat.percent = progress_percent(enrollment)
            seat.done = bool(enrollment.completed_at)
            progress = LessonProgress.objects.filter(enrollment=enrollment)
            seat.last_seen = progress.order_by("-last_seen_at").values_list("last_seen_at", flat=True).first()
            seat.minutes = sum(progress.values_list("seconds_spent", flat=True)) // 60
    return seats


@login_required
def license_export(request, pk):
    """Export CSV de la progression de l'équipe."""
    import csv

    lic = get_object_or_404(License.objects.select_related("course"), pk=pk, owner=request.user)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="equipe-{lic.pk}.csv"'
    writer = csv.writer(response)
    writer.writerow(["Place", gettext("Courriel invité"), "Membre", "Progression (%)", gettext("Terminé"), gettext("Dernière activité"), "Minutes"])
    for i, seat in enumerate(_seat_rows(lic), 1):
        def safe(v):  # neutralise l'injection de formules dans Excel
            v = str(v or "")
            return "'" + v if v[:1] in "=+-@" else v
        writer.writerow([i, safe(seat.email), safe(seat.user.username if seat.user else ""), seat.percent,
                         "oui" if seat.done else "non", seat.last_seen.date().isoformat() if seat.last_seen else "",
                         seat.minutes])
    return response


@login_required
@require_POST
def license_invite(request, pk, seat_id):
    lic = get_object_or_404(License, pk=pk, owner=request.user)
    seat = get_object_or_404(LicenseSeat, pk=seat_id, license=lic)
    email = request.POST.get("email", "").strip()
    try:
        validate_email(email)
        groups.invite(seat, email)
    except ValidationError:
        messages.error(request, gettext("Ce courriel n'est pas valide."))
    except groups.GroupError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, gettext("Invitation envoyée à %(email)s.") % {"email": email})
    return redirect("marketplace:license_manage", pk=pk)
