"""Moteur de parcours et moteur de quiz : progression, prérequis, correction."""
from django.utils.translation import gettext
from django.db import transaction
from django.utils import timezone

from analytics.logging import log_activity
from analytics.models import ActivityLog
from courses.models import Lesson
from notifications.models import Notification
from notifications.services import Msg, notify

from .models import LessonProgress, QuizAttempt


class LessonLocked(Exception):
    """La leçon demandée a un prérequis non terminé."""


class AssignmentRequired(Exception):
    """Un devoir ne se termine qu'en le rendant."""


class QuizRequired(Exception):
    """Une leçon de type quiz ne se termine qu'en réussissant le quiz."""


# ---------------------------------------------------------------- parcours

def course_lessons(course):
    return list(
        Lesson.objects.filter(module__course=course)
        .select_related("module", "prerequisite")
        .order_by("module__order", "module_id", "order", "id")
    )


def completed_lesson_ids(enrollment):
    return set(
        LessonProgress.objects.filter(enrollment=enrollment, completed=True).values_list("lesson_id", flat=True)
    )


def progress_percent(enrollment, lessons=None, done_ids=None):
    lessons = course_lessons(enrollment.course) if lessons is None else lessons
    if not lessons:
        return 0
    done_ids = completed_lesson_ids(enrollment) if done_ids is None else done_ids
    done = sum(1 for lesson in lessons if lesson.pk in done_ids)
    return int(100 * done / len(lessons))


def lock_reason(lesson, done_ids):
    """Texte expliquant pourquoi la leçon est verrouillée, ou None si elle est ouverte."""
    prereq = lesson.prerequisite
    if prereq is not None and prereq.pk not in done_ids:
        return f"Terminez d'abord « {prereq.title} »."
    return None


def is_course_complete(enrollment, lessons=None, done_ids=None):
    """Un cours est terminé quand toutes les leçons des modules obligatoires le sont."""
    lessons = course_lessons(enrollment.course) if lessons is None else lessons
    done_ids = completed_lesson_ids(enrollment) if done_ids is None else done_ids
    required = [lesson for lesson in lessons if lesson.module.is_required]
    return bool(required) and all(lesson.pk in done_ids for lesson in required)


def next_lesson(enrollment, lessons=None, done_ids=None):
    """Prochaine leçon à faire : la première non terminée et non verrouillée."""
    lessons = course_lessons(enrollment.course) if lessons is None else lessons
    done_ids = completed_lesson_ids(enrollment) if done_ids is None else done_ids
    for lesson in lessons:
        if lesson.pk not in done_ids and lock_reason(lesson, done_ids) is None:
            return lesson
    return None


def build_outline(enrollment):
    """Plan du cours avec l'état (terminée, verrouillée) de chaque leçon."""
    lessons = course_lessons(enrollment.course)
    done_ids = completed_lesson_ids(enrollment)
    modules = []
    index = {}
    for lesson in lessons:
        module = lesson.module
        if module.pk not in index:
            index[module.pk] = {"module": module, "lessons": []}
            modules.append(index[module.pk])
        index[module.pk]["lessons"].append(
            {
                "lesson": lesson,
                "done": lesson.pk in done_ids,
                "locked_reason": lock_reason(lesson, done_ids),
            }
        )
    return {
        "modules": modules,
        "percent": progress_percent(enrollment, lessons, done_ids),
        "next_lesson": next_lesson(enrollment, lessons, done_ids),
        "complete": is_course_complete(enrollment, lessons, done_ids),
    }


@transaction.atomic
def _complete(enrollment, lesson, seconds=0):
    progress, _ = LessonProgress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
    first_time = not progress.completed
    progress.completed = True
    progress.completed_at = progress.completed_at or timezone.now()
    progress.seconds_spent += max(0, int(seconds))
    progress.save()
    if first_time:
        log_activity(
            enrollment.user, ActivityLog.Action.COMPLETE_LESSON,
            course=enrollment.course, lesson=lesson, seconds=seconds,
        )
    if first_time:
        from .badges import BADGES, award_badges
        for code in award_badges(enrollment.user):
            notify(enrollment.user, Msg("Nouveau badge : %(name)s", name=BADGES[code][0]), BADGES[code][1],
                   url="/compte/tableau-de-bord/", kind=Notification.Kind.PROGRESS)
    if not enrollment.is_completed and is_course_complete(enrollment):
        enrollment.issue_certificate()
        log_activity(enrollment.user, ActivityLog.Action.COMPLETE_COURSE, course=enrollment.course)
        notify(
            enrollment.user,
            Msg("Cours terminé : %(title)s", title=enrollment.course.title),
            Msg("Bravo! Votre certificat est disponible."),
            url=f"/apprendre/{enrollment.course.slug}/certificat/",
            kind=Notification.Kind.PROGRESS,
            email=True,
        )
    return progress


def mark_lesson_complete(enrollment, lesson, seconds=0):
    """Terminer une leçon à la main (texte, vidéo, PDF), si ses prérequis sont remplis."""
    if lesson.kind == Lesson.Kind.QUIZ:
        raise QuizRequired(gettext("Réussissez le quiz pour terminer cette leçon."))
    if lesson.kind == Lesson.Kind.ASSIGNMENT:
        raise AssignmentRequired(gettext("Rendez votre devoir pour terminer cette leçon."))
    reason = lock_reason(lesson, completed_lesson_ids(enrollment))
    if reason:
        raise LessonLocked(reason)
    return _complete(enrollment, lesson, seconds)


def submit_assignment(enrollment, lesson, text):
    """Enregistre (ou remplace, tant qu'il n'est pas noté) le devoir, puis termine la leçon."""
    from .models import Submission

    reason = lock_reason(lesson, completed_lesson_ids(enrollment))
    if reason:
        raise LessonLocked(reason)
    sub, created = Submission.objects.get_or_create(enrollment=enrollment, lesson=lesson, defaults={"text": text})
    if not created:
        if sub.is_graded:
            raise ValueError(gettext("Ce devoir est déjà noté."))
        sub.text = text
        sub.save()
    if created:
        notify(enrollment.teacher or lesson.module.course.instructor, Msg("Nouveau devoir à corriger : %(title)s", title=lesson.title),
               Msg("%(user)s a rendu son devoir.", user=enrollment.user.username),
               url=f"/professeur/cours/{lesson.module.course_id}/devoirs/")
    _complete(enrollment, lesson)
    return sub


# -------------------------------------------------------------------- quiz

def grade_quiz(enrollment, quiz, submitted):
    """Corrige un quiz. `submitted` associe un id de question à un id de choix (ou None)."""
    questions = list(quiz.questions.prefetch_related("choices"))
    if not questions:
        raise ValueError(gettext("Ce quiz ne contient aucune question."))
    correct = 0
    answers = {}
    for question in questions:
        valid_ids = {c.pk for c in question.choices.all()}
        raw = submitted.get(question.pk)
        choice_id = raw if raw in valid_ids else None
        answers[str(question.pk)] = choice_id
        if choice_id and any(c.pk == choice_id and c.is_correct for c in question.choices.all()):
            correct += 1
    score = round(100 * correct / len(questions))
    passed = score >= quiz.pass_mark
    with transaction.atomic():
        attempt = QuizAttempt.objects.create(
            enrollment=enrollment, quiz=quiz, score=score, passed=passed, answers=answers
        )
        log_activity(
            enrollment.user, ActivityLog.Action.QUIZ_ATTEMPT,
            course=enrollment.course, lesson=quiz.lesson, score=score, passed=passed,
        )
        if passed:
            _complete(enrollment, quiz.lesson)
    return attempt


def quiz_review(attempt):
    """Détail question par question d'une tentative (pour le feedback immédiat)."""
    rows = []
    for question in attempt.quiz.questions.prefetch_related("choices"):
        chosen_id = attempt.answers.get(str(question.pk))
        chosen = next((c for c in question.choices.all() if c.pk == chosen_id), None)
        right = next((c for c in question.choices.all() if c.is_correct), None)
        rows.append(
            {
                "question": question,
                "chosen": chosen,
                "right": right,
                "is_correct": bool(chosen and chosen.is_correct),
            }
        )
    return rows
