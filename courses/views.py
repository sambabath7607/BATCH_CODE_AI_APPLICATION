from django.utils.translation import gettext
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from analytics.logging import log_activity
from analytics.models import ActivityLog

from billing.access import has_academy_access
from marketplace.membership import has_active_membership

from .access import can_teach_course, is_enrolled
from .forms import ReviewForm
from .models import Category, Course, Review, course_teachers
from .utils import lesson_count

SORTS = {
    "ordre": "position",  # l'ordre choisi par l'administrateur (par défaut)
    "recent": "-created_at",
    "price_asc": "price",
    "price_desc": "-price",
    "rating": "-avg_rating",
    "popular": "-n_students",
}
COURSES_PER_PAGE = 3  # page des formations : 3 par page, puis « Précédent / Suivant »


def course_list(request):
    courses = (
        Course.objects.filter(is_published=True)
        .select_related("instructor", "category")
        .annotate(avg_rating=Avg("reviews__rating"), n_students=Count("enrollments", distinct=True)).annotate(n_lessons=lesson_count())
    )
    q = request.GET.get("q", "").strip()
    category = request.GET.get("categorie", "")
    level = request.GET.get("niveau", "")
    sort = request.GET.get("tri", "ordre")
    if q:
        courses = courses.filter(
            Q(title__icontains=q) | Q(subtitle__icontains=q) | Q(description__icontains=q)
        )
    if category:
        courses = courses.filter(category__slug=category)
    if level in dict(Course.Level.choices):
        courses = courses.filter(level=level)
    if request.GET.get("gratuit") == "1":
        courses = courses.filter(price=0)
    courses = courses.order_by(SORTS.get(sort, "position"), "position", "-id")
    page = Paginator(courses, COURSES_PER_PAGE).get_page(request.GET.get("page"))
    return render(
        request,
        "courses/list.html",
        {
            "page": page,
            "categories": Category.objects.all(),
            "levels": Course.Level.choices,
            "q": q,
            "selected_category": category,
            "selected_level": level,
            "selected_sort": sort,
            "free_only": request.GET.get("gratuit") == "1",
        },
    )


def course_detail(request, slug):
    course = get_object_or_404(Course.objects.select_related("instructor", "category"), slug=slug)
    if not course.is_published and not can_teach_course(request.user, course):
        raise Http404
    modules = course.modules.prefetch_related("lessons")
    reviews = list(course.reviews.select_related("user")[:20])
    enrolled = is_enrolled(request.user, course)
    own = request.user.is_authenticated and course.instructor_id == request.user.id
    log_activity(request.user, ActivityLog.Action.VIEW_COURSE, course=course)
    return render(
        request,
        "courses/detail.html",
        {
            "course": course,
            "modules": modules,
            "reviews": reviews,
            "enrolled": enrolled,
            "own": own,
            "teachers": course_teachers(course),
            "has_membership": has_active_membership(request.user),
            "has_academy_access": has_academy_access(request.user),
            "installment_choices": [
                (n, course.price / n) for n in settings.INSTALLMENT_OPTIONS
                if course.price >= settings.INSTALLMENT_MIN_TOTAL
            ],
            "can_apply": bool(
                request.user.is_authenticated and request.user.role == "instructor" and course.is_published and not own
                and not course.teacher_links.filter(teacher=request.user).exists()
            ),
            "wished": request.user.is_authenticated and request.user.wishlist.filter(course=course).exists(),
            "tax_note": ("+ " + ", ".join(f"{n} ({r.normalize():f} %)" for n, r in settings.TAX_RATES)) if settings.TAX_RATES else "",
            "review_form": ReviewForm() if enrolled else None,
            "rating_count": course.reviews.count(),
        },
    )


COVER_TYPES = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}


def course_cover(request, slug):
    """Image de couverture : publique pour un cours publié, réservée à l'équipe du cours sinon."""
    course = get_object_or_404(Course, slug=slug)
    if not course.cover_image or (not course.is_published and not can_teach_course(request.user, course)):
        raise Http404
    content_type = COVER_TYPES.get(course.cover_image.name.rsplit(".", 1)[-1].lower())
    if not content_type:
        raise Http404
    try:
        resp = FileResponse(course.cover_image.open("rb"), content_type=content_type)
    except OSError:
        raise Http404
    # L'adresse change à chaque modification du cours (?v=…) : on peut la garder longtemps en cache.
    resp["Cache-Control"] = ("public" if course.is_published else "private") + ", max-age=604800"
    return resp


@login_required
@require_POST
def review_create(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if not is_enrolled(request.user, course):
        messages.error(request, gettext("Seuls les étudiants inscrits peuvent laisser un avis."))
        return redirect(course)
    form = ReviewForm(request.POST)
    if form.is_valid():
        Review.objects.update_or_create(
            course=course, user=request.user, defaults=form.cleaned_data
        )
        messages.success(request, gettext("Merci pour votre avis!"))
    else:
        messages.error(request, gettext("Avis invalide : choisissez une note de 1 à 5."))
    return redirect(course)


@csrf_exempt
@require_POST
def mux_webhook(request):
    """Événements Mux (vidéo prête, en erreur). Authenticité vérifiée par la signature HMAC."""
    import json

    from . import video

    if not video.mux_enabled():
        return HttpResponse(status=503)
    if not video.verify_mux_signature(request.body, request.headers.get("Mux-Signature", "")):
        return HttpResponseBadRequest("signature invalide")
    try:
        video.apply_mux_event(json.loads(request.body))
    except ValueError:
        return HttpResponseBadRequest("json invalide")
    return HttpResponse(status=200)

