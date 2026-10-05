from django.utils.translation import gettext
from datetime import datetime, timedelta

from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from courses.access import can_teach_course
from courses.models import Course
from learning.models import Enrollment

from . import ics, services
from .models import LiveSession


@login_required
def schedule(request):
    """Mes séances : celles que je donne et celles que je peux suivre."""
    now = timezone.now()
    user = request.user
    taught = LiveSession.objects.filter(teacher=user, cancelled=False, starts_at__gte=now - timedelta(hours=4)).select_related("course")
    available, booked = [], []
    enrollments = Enrollment.objects.filter(user=user).select_related("course")
    for e in enrollments:
        for s in LiveSession.objects.filter(course=e.course, cancelled=False, starts_at__gte=now - timedelta(hours=4)).select_related("teacher", "course"):
            if not services.can_attend(user, s):
                continue
            s.is_booked = s.bookings.filter(user=user).exists()
            s.left = s.seats_left()
            (booked if s.is_booked else available).append(s)
    for s in list(taught) + booked:
        s.cal = ics.add_links(s)
    recordings = (LiveSession.objects.filter(cancelled=False, starts_at__lt=now).exclude(recording_file="", recording_url="")
                  .filter(Q(teacher=user) | Q(bookings__user=user)).select_related("course", "teacher").distinct().order_by("-starts_at")[:20])
    return render(request, "live/schedule.html", {
        "taught": taught, "available": available, "booked": booked, "recordings": recordings,
        "feed_url": request.build_absolute_uri(reverse("live:calendar_feed", args=[ics.feed_token(user)])),
        "courses": [c for c in Course.objects.filter(is_published=True) if can_teach_course(user, c)] if user.is_instructor else [],
    })


@login_required
@require_POST
def create(request):
    course = get_object_or_404(Course, pk=request.POST.get("course"))
    try:
        starts = datetime.strptime(request.POST.get("starts_at", ""), "%Y-%m-%dT%H:%M")
        starts = timezone.make_aware(starts)
        duration = int(request.POST.get("duration") or 60)
        capacity = int(request.POST["capacity"]) if request.POST.get("capacity") else None
    except (ValueError, KeyError):
        messages.error(request, gettext("Date, durée ou capacité invalide."))
        return redirect("live:schedule")
    try:
        services.create_session(request.user, course, request.POST.get("kind", "group"), request.POST.get("title"),
                                request.POST.get("description", ""), starts, duration, capacity,
                                will_record=bool(request.POST.get("will_record")))
    except services.LiveError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, gettext("Séance planifiée. Vos étudiants sont prévenus."))
    return redirect("live:schedule")


@login_required
@require_POST
def book(request, pk):
    session = get_object_or_404(LiveSession, pk=pk)
    try:
        services.book(request.user, session)
    except services.LiveError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, gettext("Inscription confirmée."))
    return redirect("live:schedule")


@login_required
@require_POST
def unbook(request, pk):
    services.unbook(request.user, get_object_or_404(LiveSession, pk=pk))
    messages.info(request, gettext("Inscription annulée."))
    return redirect("live:schedule")


@login_required
@require_POST
def cancel(request, pk):
    session = get_object_or_404(LiveSession, pk=pk, teacher=request.user)
    services.cancel(session)
    messages.info(request, gettext("Séance annulée ; les inscrits sont prévenus."))
    return redirect("live:schedule")


@login_required
def room(request, pk):
    session = get_object_or_404(LiveSession.objects.select_related("course", "teacher"), pk=pk)
    if not services.can_join(request.user, session):
        raise Http404
    return render(request, "live/room.html", {
        "session": session, "cal": ics.add_links(session), "is_teacher": request.user.pk == session.teacher_id, "open": session.is_open(), "url": services.room_url(session, request.user),
        "bookings": session.bookings.select_related("user") if request.user.pk == session.teacher_id else None,
    })


def _ics_response(body, filename):
    response = HttpResponse(body, content_type="text/calendar; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
def session_ics(request, pk):
    """Fichier .ics d'une séance, pour le professeur et les inscrits seulement."""
    session = get_object_or_404(LiveSession.objects.select_related("course", "teacher"), pk=pk)
    if not services.can_join(request.user, session):
        raise Http404
    return _ics_response(ics.calendar([session], session.title), f"seance-{session.pk}.ics")


def calendar_feed(request, token):
    """Abonnement à mon calendrier (Google Agenda, Outlook, Apple) : mes séances inscrites et celles que je donne."""
    user = ics.user_from_feed_token(token)
    if user is None:
        raise Http404
    since = timezone.now() - timedelta(days=7)
    mine = LiveSession.objects.filter(starts_at__gte=since).filter(
        Q(teacher=user) | Q(bookings__user=user)).select_related("course", "teacher").distinct()
    response = HttpResponse(ics.calendar(mine, "Batch Code IA"), content_type="text/calendar; charset=utf-8")
    response["Cache-Control"] = "private, max-age=300"
    response["Referrer-Policy"] = "no-referrer"
    return response


@login_required
@require_POST
def recording_save(request, pk):
    session = get_object_or_404(LiveSession, pk=pk)
    if request.user.pk != session.teacher_id:
        raise Http404
    try:
        services.set_recording(request.user, session, request.FILES.get("recording"), request.POST.get("recording_url", ""))
    except services.LiveError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, gettext("Enregistrement ajouté. Les participants sont prévenus."))
    return redirect("live:room", pk=pk)


@login_required
@require_POST
def recording_remove(request, pk):
    session = get_object_or_404(LiveSession, pk=pk)
    if request.user.pk != session.teacher_id:
        raise Http404
    services.remove_recording(request.user, session)
    messages.success(request, gettext("Enregistrement supprimé."))
    return redirect("live:room", pk=pk)


@login_required
def recording_video(request, pk):
    """Lecture de l'enregistrement : réservée au professeur et aux inscrits, jamais d'adresse publique."""
    from courses.video import VIDEO_TYPES, ranged_response

    session = get_object_or_404(LiveSession, pk=pk)
    if not session.recording_file or not services.can_join(request.user, session):
        raise Http404
    if session.recording_file.name.lower().endswith(".webm"):
        content_type = VIDEO_TYPES[".webm"]
    else:
        content_type = VIDEO_TYPES[".mp4"]
    return ranged_response(request, session.recording_file, content_type)
