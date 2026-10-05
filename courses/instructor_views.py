"""Espace professeur : création de cours, leçons, quiz, suivi des étudiants et revenus."""
from django.utils.translation import gettext
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from django.db.models import Count, DecimalField, Max, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.permissions import instructor_required
from learning.models import Choice, Enrollment, LessonProgress, Question, Quiz, QuizAttempt, Submission
from learning.services import course_lessons, issue_certificate_if_complete, progress_percent
from marketplace.models import OrderItemShare
from notifications.services import Msg, notify

from .access import can_manage_course, can_teach_course
from .publishing import publish_course
from .forms import CourseForm, LessonForm, ModuleForm, QuestionForm, ResourceForm
from . import transcribe, video as video_mod
from .models import Course, CourseTeacher, Lesson, Module, Resource


ZERO = Value(Decimal("0.00"), output_field=DecimalField(max_digits=10, decimal_places=2))


def _owned_course(user, pk):
    course = get_object_or_404(Course, pk=pk)
    if not can_manage_course(user, course):
        raise PermissionDenied(gettext("Ce cours ne vous appartient pas."))
    return course


def _teaching_course(user, pk):
    course = get_object_or_404(Course, pk=pk)
    if not can_teach_course(user, course):
        raise PermissionDenied(gettext("Vous n'enseignez pas dans cette formation."))
    return course


def _my_shares(user):
    """Parts de revenus du professeur sur des commandes payées (hors remboursées)."""
    return OrderItemShare.objects.filter(teacher=user, item__order__status="paid")


@instructor_required
def dashboard(request):
    courses = (
        Course.objects.filter(instructor=request.user)
        .annotate(n_students=Count("enrollments", distinct=True))
        .order_by("-created_at")
    )
    teaching = (
        Course.objects.filter(teacher_links__teacher=request.user, teacher_links__status="accepted")
        .exclude(instructor=request.user).annotate(n_students=Count("enrollments", distinct=True))
    )
    applications = CourseTeacher.objects.filter(teacher=request.user).exclude(status="accepted").select_related("course")
    shares = _my_shares(request.user)
    totals = shares.aggregate(revenue=Coalesce(Sum("amount"), ZERO), sales=Count("id"))
    recent = shares.select_related("item__course", "item__order__user").order_by("-item__order__paid_at")[:8]
    taught_ids = list(Course.objects.filter(instructor=request.user).values_list("pk", flat=True)) + [c.pk for c in teaching]
    return render(
        request,
        "instructor/dashboard.html",
        {
            "courses": courses,
            "teaching": teaching,
            "applications": applications,
            "revenue": totals["revenue"],
            "sales": totals["sales"],
            "students": Enrollment.objects.filter(course_id__in=taught_ids).values("user").distinct().count(),
            "recent": recent,
        },
    )


@instructor_required
def earnings(request):
    shares = _my_shares(request.user)
    per_course = (
        shares.values("item__course__id", "item__course__title")
        .annotate(sales=Count("id"), lessons=Max("lessons"), net=Sum("amount"))
        .order_by("-net")
    )
    totals = shares.aggregate(net=Coalesce(Sum("amount"), ZERO), sent=Coalesce(Sum("transferred"), ZERO))
    history = shares.select_related("item__course", "item__order__user").order_by("-item__order__paid_at")[:50]
    from marketplace.models import Payout
    payouts = Payout.objects.filter(instructor=request.user)
    paid_out = payouts.aggregate(t=Coalesce(Sum("amount"), ZERO))["t"]
    return render(
        request,
        "instructor/earnings.html",
        {"per_course": per_course, "totals": totals, "history": history,
         "payouts": payouts[:20], "paid_out": paid_out + totals["sent"], "balance": totals["net"] - paid_out - totals["sent"],
         "manual_paid": paid_out, "stripe_sent": totals["sent"]},
    )


@instructor_required
def course_create(request):
    form = CourseForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        course = form.save(commit=False)
        course.instructor = request.user
        course.save()
        messages.success(request, gettext("Cours créé. Ajoutez maintenant des modules et des leçons."))
        return redirect("courses:course_edit", pk=course.pk)
    return render(request, "instructor/course_form.html", {"form": form, "course": None})


@instructor_required
def course_edit(request, pk):
    course = _owned_course(request.user, pk)
    old_cover = course.cover_image.name
    form = CourseForm(request.POST or None, request.FILES or None, instance=course)
    if request.method == "POST" and form.is_valid():
        form.save()
        if old_cover and old_cover != course.cover_image.name:
            course.cover_image.storage.delete(old_cover)  # image remplacée ou retirée
        messages.success(request, gettext("Cours enregistré."))
        return redirect("courses:course_edit", pk=course.pk)
    modules = course.modules.prefetch_related("lessons")
    return render(
        request,
        "instructor/course_form.html",
        {"form": form, "course": course, "modules": modules, "module_form": ModuleForm()},
    )


@instructor_required
@require_POST
def course_toggle_publish(request, pk):
    course = _owned_course(request.user, pk)
    if not course.is_published:
        state, text = publish_course(course, request.user)
        (messages.error if state == "error" else messages.success)(request, text)
        return redirect("courses:course_edit", pk=course.pk)
    course.is_published = False
    messages.success(request, gettext("Cours dépublié. Les étudiants inscrits gardent leur accès."))
    course.save(update_fields=["is_published", "review_status"])
    return redirect("courses:course_edit", pk=course.pk)


@instructor_required
@require_POST
def module_add(request, pk):
    course = _owned_course(request.user, pk)
    form = ModuleForm(request.POST)
    if form.is_valid():
        module = form.save(commit=False)
        module.course = course
        module.save()
        messages.success(request, gettext("Module ajouté."))
    else:
        messages.error(request, gettext("Module invalide : donnez-lui un titre."))
    return redirect("courses:course_edit", pk=course.pk)


@instructor_required
@require_POST
def module_delete(request, pk):
    module = get_object_or_404(Module, pk=pk)
    course = _owned_course(request.user, module.course_id)
    module.delete()
    messages.success(request, gettext("Module supprimé avec ses leçons."))
    return redirect("courses:course_edit", pk=course.pk)


@instructor_required
def lesson_create(request, pk):
    course = _owned_course(request.user, pk)
    if not course.modules.exists():
        messages.error(request, gettext("Créez d'abord un module pour y placer la leçon."))
        return redirect("courses:course_edit", pk=course.pk)
    form = LessonForm(request.POST or None, request.FILES or None, course=course)
    if request.method == "POST" and form.is_valid():
        lesson = form.save()
        messages.success(request, gettext("Leçon créée."))
        if lesson.kind == Lesson.Kind.QUIZ:
            return redirect("courses:quiz_edit", pk=lesson.pk)
        return redirect("courses:course_edit", pk=course.pk)
    return render(request, "instructor/lesson_form.html", {"form": form, "course": course, "lesson": None})


@instructor_required
def lesson_edit(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    course = _owned_course(request.user, lesson.module.course_id)
    form = LessonForm(request.POST or None, request.FILES or None, instance=lesson, course=course)
    resource_form = ResourceForm()
    if request.method == "POST":
        if request.POST.get("action") == "add_resource":
            resource_form = ResourceForm(request.POST, request.FILES)
            if resource_form.is_valid():
                resource = resource_form.save(commit=False)
                resource.lesson = lesson
                resource.save()
                messages.success(request, gettext("Ressource ajoutée."))
                return redirect("courses:lesson_edit", pk=lesson.pk)
        elif request.POST.get("action") == "delete_resource":
            Resource.objects.filter(pk=request.POST.get("resource_id"), lesson=lesson).delete()
            messages.success(request, gettext("Ressource supprimée."))
            return redirect("courses:lesson_edit", pk=lesson.pk)
        elif form.is_valid():
            form.save()
            messages.success(request, gettext("Leçon enregistrée."))
            if lesson.kind == Lesson.Kind.QUIZ:
                return redirect("courses:quiz_edit", pk=lesson.pk)
            return redirect("courses:course_edit", pk=course.pk)
    return render(
        request,
        "instructor/lesson_form.html",
        {"form": form, "course": course, "lesson": lesson, "resource_form": resource_form,
         "mux_enabled": video_mod.mux_enabled(), "transcribe_enabled": transcribe.enabled()},
    )


@instructor_required
@require_POST
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    course = _owned_course(request.user, lesson.module.course_id)
    lesson.delete()
    messages.success(request, gettext("Leçon supprimée."))
    return redirect("courses:course_edit", pk=course.pk)


@instructor_required
def quiz_edit(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk, kind=Lesson.Kind.QUIZ)
    course = _owned_course(request.user, lesson.module.course_id)
    quiz, _ = Quiz.objects.get_or_create(lesson=lesson, defaults={"title": lesson.title})
    form = QuestionForm()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_question":
            form = QuestionForm(request.POST)
            if form.is_valid():
                question = Question.objects.create(
                    quiz=quiz,
                    text=form.cleaned_data["text"],
                    explanation=form.cleaned_data["explanation"],
                    order=quiz.questions.count() + 1,
                )
                Choice.objects.bulk_create(
                    Choice(question=question, text=text, is_correct=ok) for text, ok in form.choices()
                )
                messages.success(request, gettext("Question ajoutée."))
                return redirect("courses:quiz_edit", pk=lesson.pk)
        elif action == "delete_question":
            Question.objects.filter(pk=request.POST.get("question_id"), quiz=quiz).delete()
            messages.success(request, gettext("Question supprimée."))
            return redirect("courses:quiz_edit", pk=lesson.pk)
        elif action == "pass_mark":
            try:
                mark = int(request.POST.get("pass_mark", ""))
            except ValueError:
                mark = -1
            if 1 <= mark <= 100:
                quiz.pass_mark = mark
                quiz.save(update_fields=["pass_mark"])
                messages.success(request, gettext("Seuil de réussite mis à jour."))
            else:
                messages.error(request, gettext("Le seuil doit être entre 1 et 100."))
            return redirect("courses:quiz_edit", pk=lesson.pk)
    questions = quiz.questions.prefetch_related("choices")
    return render(
        request,
        "instructor/quiz_form.html",
        {"lesson": lesson, "course": course, "quiz": quiz, "questions": questions, "form": form},
    )


@instructor_required
def course_students(request, pk):
    course = _teaching_course(request.user, pk)
    lessons = course_lessons(course)
    rows = []
    enrollments = Enrollment.objects.filter(course=course).select_related("user")
    if not can_manage_course(request.user, course):
        enrollments = enrollments.filter(teacher=request.user)  # un professeur voit ses propres étudiants
    for enrollment in enrollments:
        last = (
            LessonProgress.objects.filter(enrollment=enrollment).order_by("-last_seen_at").values_list("last_seen_at", flat=True).first()
        )
        attempts = QuizAttempt.objects.filter(enrollment=enrollment)
        average = attempts.aggregate(avg=Sum("score"), n=Count("id"))
        rows.append(
            {
                "enrollment": enrollment,
                "percent": progress_percent(enrollment, lessons),
                "last_activity": last or enrollment.enrolled_at,
                "quiz_avg": round(average["avg"] / average["n"]) if average["n"] else None,
                "minutes": (
                    LessonProgress.objects.filter(enrollment=enrollment).aggregate(s=Coalesce(Sum("seconds_spent"), 0))["s"] // 60
                ),
            }
        )
    # questions les plus ratées sur l'ensemble de la classe
    hard = []
    for quiz in Quiz.objects.filter(lesson__module__course=course):
        attempts = list(quiz.attempts.all())
        if not attempts:
            continue
        for question in quiz.questions.prefetch_related("choices"):
            right_ids = {c.pk for c in question.choices.all() if c.is_correct}
            wrong = sum(1 for a in attempts if a.answers.get(str(question.pk)) not in right_ids)
            hard.append({"question": question, "quiz": quiz, "fail_rate": round(100 * wrong / len(attempts)), "attempts": len(attempts)})
    hard.sort(key=lambda r: r["fail_rate"], reverse=True)
    return render(
        request,
        "instructor/students.html",
        {"course": course, "rows": rows, "hard_questions": hard[:8]},
    )


@instructor_required
def course_assignments(request, pk):
    course = _teaching_course(request.user, pk)
    subs = Submission.objects.filter(lesson__module__course=course)
    if not can_manage_course(request.user, course):
        subs = subs.filter(enrollment__teacher=request.user)
    subs = subs.select_related("lesson", "enrollment__user").order_by("graded_at", "-submitted_at")
    return render(request, "instructor/assignments.html", {"course": course, "subs": subs})


@instructor_required
def assignment_grade(request, pk):
    sub = get_object_or_404(Submission.objects.select_related("lesson__module__course", "enrollment__user"), pk=pk)
    course = sub.lesson.module.course
    if not (can_manage_course(request.user, course) or sub.enrollment.teacher_id == request.user.id):
        raise PermissionDenied(gettext("Ce devoir n'est pas celui d'un de vos étudiants."))
    if request.method == "POST":
        try:
            score = int(request.POST.get("score", ""))
        except ValueError:
            score = -1
        if not 0 <= score <= 100:
            messages.error(request, gettext("La note doit être un nombre entre 0 et 100."))
        else:
            sub.score = score
            sub.feedback = request.POST.get("feedback", "").strip()[:4000]
            sub.graded_at = timezone.now()
            sub.save()
            notify(sub.enrollment.user, Msg("Devoir corrigé : %(title)s", title=sub.lesson.title), Msg("Note : %(score)s / 100", score=score),
                   url=sub.lesson.get_absolute_url(), email=True)
            issue_certificate_if_complete(sub.enrollment)  # c'était peut-être le dernier devoir à réussir
            messages.success(request, gettext("Note enregistrée."))
            return redirect("courses:course_assignments", pk=course.pk)
    return render(request, "instructor/assignment_grade.html", {"sub": sub, "course": course})


@instructor_required
def teach_course(request, pk):
    """Vue d'un professeur accepté : ses étudiants et leurs devoirs pour cette formation."""
    course = _teaching_course(request.user, pk)
    mine = Enrollment.objects.filter(course=course, teacher=request.user)
    return render(request, "instructor/teach_course.html", {
        "course": course, "student_count": mine.count(), "is_lead": can_manage_course(request.user, course),
    })


@instructor_required
@require_POST
def apply_to_teach(request, course_id):
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    if course.instructor_id == request.user.id:
        messages.info(request, gettext("Vous êtes déjà le responsable de cette formation."))
        return redirect(course)
    link, created = CourseTeacher.objects.get_or_create(
        course=course, teacher=request.user, defaults={"message": request.POST.get("message", "").strip()[:1500]}
    )
    if not created:
        messages.info(request, gettext("Votre candidature est déjà enregistrée (%(lower)s).") % {"lower": link.get_status_display().lower()})
        return redirect(course)
    for admin_user in get_user_model().objects.filter(role="admin", is_active=True):
        notify(admin_user, Msg("Candidature : %(user)s → %(title)s", user=request.user.username, title=course.title), link.message[:140],
               url="/admin/courses/courseteacher/?status__exact=pending")
    messages.success(request, gettext("Candidature envoyée. Un administrateur vous répondra."))
    return redirect(course)


@instructor_required
@require_POST
def lesson_mux_upload(request, pk):
    """Adresse de téléversement direct vers Mux pour une leçon vidéo (le fichier ne passe pas par ce serveur)."""
    import requests
    from django.http import JsonResponse

    from . import video

    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    _owned_course(request.user, lesson.module.course_id)
    if lesson.kind != Lesson.Kind.VIDEO or not video.mux_enabled():
        return JsonResponse({"detail": gettext("Mux n'est pas configuré ou la leçon n'est pas une vidéo.")}, status=400)
    auto = request.POST.get("auto_captions") == "1"
    if auto and (lesson.captions_lang or "fr")[:2] not in video.MUX_CAPTION_LANGS:
        return JsonResponse({"detail": gettext("Mux ne sait pas générer de sous-titres dans cette langue.")}, status=400)
    try:
        url = video.create_mux_upload(lesson, auto_captions=auto)
    except requests.RequestException:
        return JsonResponse({"detail": gettext("Mux est injoignable. Réessayez.")}, status=502)
    lesson.mux_status = "processing"
    lesson.mux_playback_id = ""
    lesson.save(update_fields=["mux_status", "mux_playback_id"])
    return JsonResponse({"url": url})


@instructor_required
@require_POST
def lesson_auto_captions(request, pk):
    """Génère les sous-titres (et la transcription) d'une vidéo téléversée avec le service de transcription."""
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    _owned_course(request.user, lesson.module.course_id)
    if lesson.kind != Lesson.Kind.VIDEO or not lesson.video_file:
        messages.error(request, gettext("Téléversez d'abord un fichier vidéo : la transcription ne s'applique pas aux liens ni à Mux."))
    elif not transcribe.enabled():
        messages.error(request, gettext("La transcription automatique n'est pas configurée sur ce site."))
    elif lesson.transcript_status == "processing":
        messages.info(request, gettext("La transcription est déjà en cours."))
    else:
        transcribe.start(lesson)
        if Lesson.objects.get(pk=lesson.pk).transcript_status == "ready":
            messages.success(request, gettext("Sous-titres générés. Relisez-les avant de publier."))
        else:
            messages.success(request, gettext("Transcription lancée. Revenez dans quelques minutes : relisez les sous-titres avant de publier."))
    return redirect("courses:lesson_edit", pk=lesson.pk)
