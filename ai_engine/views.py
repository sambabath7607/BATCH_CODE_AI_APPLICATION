from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.permissions import instructor_required
from courses.access import can_teach_course, can_open_lesson
from courses.models import Course, Lesson
from learning.models import Choice, Enrollment, Question, Quiz, QuizAttempt

from . import services
from .services import AIUnavailable


def _owned_lesson(user, pk, **filters):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk, **filters)
    if not can_teach_course(user, lesson.module.course):
        raise PermissionDenied("Cette leçon ne vous appartient pas.")
    return lesson


def _result(request, title, text, back_url, back_label):
    return render(request, "ai_engine/result.html", {"title": title, "text": text, "back_url": back_url, "back_label": back_label})


# ------------------------------------------------------------- professeur

@instructor_required
@require_POST
def generate_quiz(request, pk):
    lesson = _owned_lesson(request.user, pk, kind=Lesson.Kind.QUIZ)
    quiz, _ = Quiz.objects.get_or_create(lesson=lesson, defaults={"title": lesson.title})
    try:
        count = int(request.POST.get("count", 5))
    except ValueError:
        count = 5
    try:
        questions = services.generate_quiz(request.user, lesson, count)
    except AIUnavailable as exc:
        messages.error(request, str(exc))
        return redirect("courses:quiz_edit", pk=lesson.pk)
    start = quiz.questions.count()
    for offset, item in enumerate(questions, start=1):
        question = Question.objects.create(
            quiz=quiz, text=item["text"], explanation=item["explanation"], order=start + offset
        )
        Choice.objects.bulk_create(
            Choice(question=question, text=text, is_correct=(i == item["correct"])) for i, text in enumerate(item["choices"])
        )
    messages.success(request, f"{len(questions)} question(s) ajoutée(s). Relisez-les avant de publier le cours.")
    return redirect("courses:quiz_edit", pk=lesson.pk)


@instructor_required
@require_POST
def generate_lesson(request, pk):
    lesson = _owned_lesson(request.user, pk, kind=Lesson.Kind.TEXT)
    if lesson.content.strip() and request.POST.get("replace") != "1":
        messages.error(request, "La leçon contient déjà du texte : cochez « Remplacer le contenu » pour le régénérer.")
        return redirect("courses:lesson_edit", pk=lesson.pk)
    try:
        lesson.content = services.generate_lesson_content(request.user, lesson, request.POST.get("notes", ""))
    except AIUnavailable as exc:
        messages.error(request, str(exc))
        return redirect("courses:lesson_edit", pk=lesson.pk)
    lesson.save(update_fields=["content"])
    messages.success(request, "Brouillon généré : relisez-le et corrigez-le avant de publier.")
    return redirect("courses:lesson_edit", pk=lesson.pk)


@instructor_required
@require_POST
def class_summary(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not can_teach_course(request.user, course):
        raise PermissionDenied("Ce cours ne vous appartient pas.")
    hard = []
    for quiz in Quiz.objects.filter(lesson__module__course=course):
        attempts = list(quiz.attempts.all())
        for question in quiz.questions.prefetch_related("choices"):
            if not attempts:
                continue
            right_ids = {c.pk for c in question.choices.all() if c.is_correct}
            wrong = sum(1 for a in attempts if a.answers.get(str(question.pk)) not in right_ids)
            hard.append({"question": question, "fail_rate": round(100 * wrong / len(attempts)), "attempts": len(attempts)})
    hard.sort(key=lambda r: r["fail_rate"], reverse=True)
    back = redirect("courses:course_students", pk=course.pk).url
    try:
        text = services.summarize_class_difficulties(request.user, course, hard[:8])
    except AIUnavailable as exc:
        messages.error(request, str(exc))
        return redirect(back)
    return _result(request, f"Analyse de la classe · {course.title}", text, back, "Retour aux étudiants")


# --------------------------------------------------------------- étudiant

@login_required
@require_POST
def tutor(request, pk):
    """Question à l'assistant, depuis la page d'une leçon (réponse JSON)."""
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    if not can_open_lesson(request.user, lesson):
        return JsonResponse({"error": "Accès refusé à cette leçon."}, status=403)
    try:
        answer = services.tutor_answer(request.user, lesson, request.POST.get("question", ""), request.POST.get("code", ""))
    except AIUnavailable as exc:
        return JsonResponse({"error": str(exc)}, status=503)
    return JsonResponse({"answer": answer})


@login_required
@require_POST
def explain_attempt(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("quiz__lesson__module__course"), pk=attempt_id, enrollment__user=request.user
    )
    course = attempt.quiz.lesson.module.course
    back = redirect("learning:quiz_result", slug=course.slug, attempt_id=attempt.pk).url
    try:
        text = services.explain_mistakes(request.user, attempt)
    except AIUnavailable as exc:
        messages.error(request, str(exc))
        return redirect(back)
    return _result(request, "Comprendre mes erreurs", text, back, "Retour aux résultats")


@login_required
@require_POST
def analyze_progress(request, slug):
    enrollment = get_object_or_404(Enrollment.objects.select_related("course"), user=request.user, course__slug=slug)
    back = redirect("learning:course_home", slug=slug).url
    try:
        text = services.analyze_difficulties(request.user, enrollment)
    except AIUnavailable as exc:
        messages.error(request, str(exc))
        return redirect(back)
    return _result(request, f"Mes difficultés · {enrollment.course.title}", text, back, "Retour au cours")


@login_required
def recommendations(request):
    """GET : suggestions sans IA. POST : suggestions personnalisées par Claude."""
    used_ai = False
    error = None
    picks = []
    if request.method == "POST":
        try:
            picks = services.recommend_courses(request.user)
            used_ai = True
        except AIUnavailable as exc:
            error = str(exc)
    if not picks:
        picks = services.heuristic_recommendations(request.user)
    return render(request, "ai_engine/recommendations.html", {"picks": picks, "used_ai": used_ai, "error": error})
