"""Pages de Batch Academy. Les pages qui existaient déjà (catalogue, fiche de cours, parcours, mes cours)
gardent leur adresse canonique : les adresses /academy/… y redirigent (301), sans contenu dupliqué."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.urls import reverse

from core.divisions import Division, division

from . import services


def home(request):
    return render(request, "academy/home.html", {
        "division": division(Division.ACADEMY),
        "tracks": services.tracks_overview(),
        "counts": services.free_and_paid_counts(),
    })


def courses(request):
    url = reverse("courses:list")
    track = request.GET.get("piste", "")
    if track in services.TRACKS:
        return render(request, "academy/track.html", {
            "division": division(Division.ACADEMY), "track": track,
            "info": next((s for s in division(Division.ACADEMY).subdivisions if s.slug == track), None),
            "page": Paginator(services.courses_for_track(track).order_by("price", "-created_at"), 12).get_page(request.GET.get("page")),
        })
    query = request.META.get("QUERY_STRING", "")
    return redirect(f"{url}?{query}" if query else url, permanent=True)


def course_detail(request, slug):
    return redirect("courses:detail", slug=slug, permanent=True)


def learning_paths(request):
    return redirect("learning:paths", permanent=True)


def instructors(request):
    page = Paginator(services.instructors(), 24).get_page(request.GET.get("page"))
    return render(request, "academy/instructors.html", {"division": division(Division.ACADEMY), "page": page})


@login_required
def dashboard(request):
    rows, summary = services.progress_overview(request.user)
    in_progress = [r for r in rows if not r["enrollment"].is_completed][:4]
    return render(request, "academy/dashboard.html", {
        "division": division(Division.ACADEMY), "rows": in_progress, "summary": summary,
        "certificates": services.certificates(request.user)[:3],
    })


@login_required
def my_courses(request):
    return redirect("learning:my_courses")


@login_required
def progress(request):
    rows, summary = services.progress_overview(request.user)
    return render(request, "academy/progress.html", {"division": division(Division.ACADEMY), "rows": rows, "summary": summary})


@login_required
def projects(request):
    """Projets de l'étudiant : devoirs rendus (note, commentaire) et devoirs à faire dans ses cours."""
    from courses.models import Lesson
    from learning.models import Enrollment, Submission

    submissions = (Submission.objects.filter(enrollment__user=request.user)
                   .select_related("lesson", "enrollment__course").order_by("-submitted_at"))
    done = set(submissions.values_list("lesson_id", flat=True))
    course_ids = Enrollment.objects.filter(user=request.user).values_list("course_id", flat=True)
    todo = (Lesson.objects.filter(module__course_id__in=course_ids, kind=Lesson.Kind.ASSIGNMENT).exclude(pk__in=done)
            .select_related("module__course").order_by("module__course__title", "module__order", "order")[:30])
    return render(request, "academy/projects.html", {"division": division(Division.ACADEMY), "submissions": submissions,
                                                     "todo": todo})


@login_required
def certificates(request):
    return render(request, "academy/certificates.html", {
        "division": division(Division.ACADEMY), "certificates": services.certificates(request.user),
    })
