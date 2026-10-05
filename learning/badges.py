"""Badges, séries d'apprentissage et points. Tout se calcule à partir de la progression réelle."""
from django.utils.translation import gettext_lazy
from datetime import timedelta

from django.utils import timezone

from .models import Enrollment, LessonProgress, QuizAttempt, UserBadge

POINTS_PER_LESSON = 10
POINTS_PER_COURSE = 100

# code -> (nom, description, test sur les statistiques)
BADGES = {
    "first_lesson": (gettext_lazy("Premier pas"), gettext_lazy("Terminer une première leçon"), lambda s: s["lessons"] >= 1),
    "ten_lessons": (gettext_lazy("En route"), gettext_lazy("Terminer 10 leçons"), lambda s: s["lessons"] >= 10),
    "fifty_lessons": (gettext_lazy("Assidu"), gettext_lazy("Terminer 50 leçons"), lambda s: s["lessons"] >= 50),
    "first_course": (gettext_lazy("Diplômé"), gettext_lazy("Terminer un cours et obtenir son certificat"), lambda s: s["courses"] >= 1),
    "three_courses": (gettext_lazy("Collectionneur"), gettext_lazy("Terminer 3 cours"), lambda s: s["courses"] >= 3),
    "quiz_ace": (gettext_lazy("Sans faute"), gettext_lazy("Obtenir 100 % à un quiz"), lambda s: s["perfect_quiz"]),
    "streak_3": (gettext_lazy("3 jours de suite"), gettext_lazy("Apprendre 3 jours consécutifs"), lambda s: s["best_streak"] >= 3),
    "streak_7": (gettext_lazy("Semaine complète"), gettext_lazy("Apprendre 7 jours consécutifs"), lambda s: s["best_streak"] >= 7),
}


def _streaks(days):
    """(série en cours, meilleure série) à partir d'un ensemble de dates."""
    if not days:
        return 0, 0
    ordered = sorted(days)
    best = run = 1
    for prev, cur in zip(ordered, ordered[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        best = max(best, run)
    today = timezone.localdate()
    current = 0
    if today in days or (today - timedelta(days=1)) in days:
        day = today if today in days else today - timedelta(days=1)
        while day in days:
            current += 1
            day -= timedelta(days=1)
    return current, best


def user_stats(user):
    done = list(
        LessonProgress.objects.filter(enrollment__user=user, completed=True, completed_at__isnull=False)
        .values_list("completed_at", flat=True)
    )
    days = {timezone.localtime(d).date() for d in done}
    current, best = _streaks(days)
    return {
        "lessons": len(done),
        "courses": Enrollment.objects.filter(user=user, completed_at__isnull=False).count(),
        "perfect_quiz": QuizAttempt.objects.filter(enrollment__user=user, score=100).exists(),
        "streak": current,
        "best_streak": best,
    }


def points(stats):
    return stats["lessons"] * POINTS_PER_LESSON + stats["courses"] * POINTS_PER_COURSE


def award_badges(user):
    """Attribue les badges mérités ; retourne la liste des nouveaux codes."""
    stats = user_stats(user)
    have = set(UserBadge.objects.filter(user=user).values_list("code", flat=True))
    new = [code for code, (_, _, test) in BADGES.items() if code not in have and test(stats)]
    for code in new:
        UserBadge.objects.get_or_create(user=user, code=code)
    return new


def badge_cards(user):
    have = {b.code: b for b in UserBadge.objects.filter(user=user)}
    return [
        {"code": c, "name": n, "description": d, "earned": c in have, "date": have[c].awarded_at if c in have else None}
        for c, (n, d, _) in BADGES.items()
    ]
