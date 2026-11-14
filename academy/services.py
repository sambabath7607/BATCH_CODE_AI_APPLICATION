"""Batch Academy : façade des formations (le contenu vit dans `courses`, l'apprentissage dans `learning`).

Pistes de l'Academy (image du cahier des charges) : Programming, Python, Django, AI, DevOps, Automation.
Un cours appartient à une piste par sa catégorie ou par un mot-clé de son titre ; aucune table en plus,
et une nouvelle piste = une entrée dans TRACKS (+ la sous-division dans core/divisions.py).
"""
from django.db.models import Avg, Count, Q

from core.divisions import Division, division
from courses.models import Course, Lesson
from learning.models import Enrollment, LessonProgress, QuizAttempt
from courses.utils import lesson_count

TRACKS = {
    "programming": {"categories": ["programmation", "programming", "html-css", "javascript"], "keywords": ["html", "javascript", "programmation"]},
    "python": {"categories": ["python"], "keywords": ["python"]},
    "django": {"categories": ["django"], "keywords": ["django"]},
    "ai": {"categories": ["ia", "intelligence-artificielle", "ai"], "keywords": ["intelligence artificielle", " ia ", "ia :", "claude", "llm"]},
    "devops": {"categories": ["devops"], "keywords": ["devops", "docker", "linux", "kubernetes"]},
    "automation": {"categories": ["automatisation", "automation"], "keywords": ["automatis", "automation", "workflow"]},
}


def published_courses():
    return (Course.objects.filter(is_published=True).select_related("instructor", "category")
            .annotate(avg_rating=Avg("reviews__rating"), n_students=Count("enrollments", distinct=True)).annotate(n_lessons=lesson_count()))


def track_filter(slug):
    track = TRACKS[slug]
    q = Q(category__slug__in=track["categories"])
    for word in track["keywords"]:
        q |= Q(title__icontains=word)
    return q


def tracks_overview(limit=4):
    """Pour chaque piste : sa description et quelques cours publiés (gratuits d'abord).
    Mis en cache 5 minutes ; la clé change dès qu'un cours est modifié (une seule petite requête pour le savoir)."""
    from django.core.cache import cache
    from django.db.models import Max
    from django.utils.translation import get_language

    stamp = Course.objects.aggregate(m=Max("updated_at"), n=Count("id"))
    key = f"academy:tracks:{limit}:{get_language()}:{stamp['n']}:{stamp['m'].timestamp() if stamp['m'] else 0}"
    cached = cache.get(key)
    if cached is not None:
        return cached
    info = {sub.slug: sub for sub in division(Division.ACADEMY).subdivisions}
    out = []
    for slug in TRACKS:
        courses = list(published_courses().filter(track_filter(slug)).order_by("price", "-created_at")[:limit])
        out.append({"slug": slug, "info": info.get(slug), "courses": courses})
    cache.set(key, out, 300)
    return out


def courses_for_track(slug):
    return published_courses().filter(track_filter(slug)) if slug in TRACKS else published_courses()


def free_and_paid_counts():
    qs = Course.objects.filter(is_published=True)
    return {"free": qs.filter(price=0).count(), "paid": qs.filter(price__gt=0).count()}


def instructors():
    """Professeurs qui ont au moins un cours publié, avec leur nombre de cours et d'étudiants."""
    from accounts.models import User

    return (User.objects.filter(is_active=True, courses_taught__is_published=True)
            .annotate(n_courses=Count("courses_taught", filter=Q(courses_taught__is_published=True), distinct=True),
                      n_students=Count("courses_taught__enrollments", distinct=True))
            .order_by("-n_students", "username"))


def progress_overview(user):
    """Progression de tous les cours d'un étudiant en 4 requêtes (pas de N+1)."""
    enrollments = list(Enrollment.objects.filter(user=user).select_related("course", "course__instructor"))
    course_ids = [e.course_id for e in enrollments]
    totals = dict(Lesson.objects.filter(module__course_id__in=course_ids).values_list("module__course_id")
                  .annotate(n=Count("id")).values_list("module__course_id", "n"))
    done = dict(LessonProgress.objects.filter(enrollment__in=enrollments, completed=True).values_list("enrollment_id")
                .annotate(n=Count("id")).values_list("enrollment_id", "n"))
    quizzes = dict(QuizAttempt.objects.filter(enrollment__in=enrollments, passed=True).values_list("enrollment_id")
                   .annotate(n=Count("quiz", distinct=True)).values_list("enrollment_id", "n"))
    rows = []
    for e in enrollments:
        total = totals.get(e.course_id, 0)
        completed = done.get(e.pk, 0)
        rows.append({"enrollment": e, "course": e.course, "total": total, "done": completed,
                     "percent": int(100 * completed / total) if total else 0, "quizzes": quizzes.get(e.pk, 0)})
    summary = {
        "courses": len(rows),
        "completed": sum(1 for r in rows if r["enrollment"].is_completed),
        "lessons": sum(r["done"] for r in rows),
        "average": int(sum(r["percent"] for r in rows) / len(rows)) if rows else 0,
    }
    return rows, summary


def certificates(user):
    return Enrollment.objects.filter(user=user, certificate_code__isnull=False).select_related("course").order_by("-completed_at")

