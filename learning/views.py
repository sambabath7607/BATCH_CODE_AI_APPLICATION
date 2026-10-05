from django.utils.translation import gettext
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.http import FileResponse, Http404, HttpResponse
from django.conf import settings
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from analytics.logging import log_activity
from analytics.models import ActivityLog
from courses.access import can_teach_course, can_open_lesson
from courses.models import Course, Lesson, Resource, course_teachers
from courses.utils import video_embed_url
from courses.video import video_info
from notifications.services import Msg, notify

from .forms import DiscussionForm, ReplyForm
from .models import Discussion, Enrollment, LearningPath, QuizAttempt, Submission
from .services import (
    AssignmentRequired,
    LessonLocked,
    QuizRequired,
    submit_assignment,
    build_outline,
    completed_lesson_ids,
    grade_quiz,
    lock_reason,
    mark_lesson_complete,
    progress_percent,
    quiz_review,
    required_lessons_done,
)

MAX_SECONDS_PER_REPORT = 4 * 60 * 60  # on ignore les durées irréalistes envoyées par le navigateur


def _enrollment(user, course):
    if not user.is_authenticated:
        return None
    return Enrollment.objects.filter(user=user, course=course).first()


@login_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related("course", "course__instructor")
    cards = [{"enrollment": e, "percent": progress_percent(e)} for e in enrollments]
    return render(request, "learning/my_courses.html", {"cards": cards})


@login_required
def course_home(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment = _enrollment(request.user, course)
    if enrollment is None:
        if can_teach_course(request.user, course):
            return redirect(course)
        messages.error(request, gettext("Achetez ce cours pour y accéder."))
        return redirect(course)
    outline = build_outline(enrollment)
    return render(
        request, "learning/course_home.html", {"course": course, "enrollment": enrollment, "outline": outline}
    )


def lesson_view(request, slug, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course", "prerequisite"), pk=pk, module__course__slug=slug)
    course = lesson.module.course
    if not course.is_published and not can_teach_course(request.user, course):
        raise Http404
    if not can_open_lesson(request.user, lesson):
        if not request.user.is_authenticated:
            messages.info(request, gettext("Connectez-vous pour accéder à vos cours."))
            return redirect_to_login(request.get_full_path())
        messages.error(request, gettext("Cette leçon fait partie d'un cours payant."))
        return redirect(course)

    enrollment = _enrollment(request.user, course)
    done_ids = completed_lesson_ids(enrollment) if enrollment else set()
    reason = lock_reason(lesson, done_ids) if enrollment else None
    if reason:
        messages.error(request, reason)
        return redirect("learning:course_home", slug=course.slug)

    log_activity(request.user, ActivityLog.Action.OPEN_LESSON, course=course, lesson=lesson)
    quiz = getattr(lesson, "quiz", None) if lesson.kind == Lesson.Kind.QUIZ else None
    outline = build_outline(enrollment) if enrollment else None
    return render(
        request,
        "learning/lesson.html",
        {
            "course": course,
            "lesson": lesson,
            "enrollment": enrollment,
            "done": lesson.pk in done_ids,
            "outline": outline,
            "embed_url": video_embed_url(lesson.video_url),
            "video": video_info(lesson) if lesson.kind == Lesson.Kind.VIDEO else None,
            "quiz": quiz,
            "questions": quiz.questions.prefetch_related("choices") if quiz else [],
            "last_attempt": (
                QuizAttempt.objects.filter(enrollment=enrollment, quiz=quiz).first() if enrollment and quiz else None
            ),
            "resources": lesson.resources.all(),
            "submission": (
                Submission.objects.filter(enrollment=enrollment, lesson=lesson).first()
                if enrollment and lesson.kind == Lesson.Kind.ASSIGNMENT else None
            ),
        },
    )


@login_required
@require_POST
def lesson_complete(request, slug, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course", "prerequisite"), pk=pk, module__course__slug=slug)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
    try:
        seconds = min(max(int(request.POST.get("seconds", 0)), 0), MAX_SECONDS_PER_REPORT)
    except ValueError:
        seconds = 0
    try:
        mark_lesson_complete(enrollment, lesson, seconds)
    except (LessonLocked, QuizRequired, AssignmentRequired) as exc:
        messages.error(request, str(exc))
        return redirect(lesson.get_absolute_url())
    enrollment.refresh_from_db()
    if enrollment.is_completed:
        messages.success(request, gettext("Cours terminé! Votre certificat est prêt."))
        return redirect("learning:certificate", slug=lesson.module.course.slug)
    messages.success(request, gettext("Leçon terminée."))
    target = build_outline(enrollment)["next_lesson"]
    if target:
        return redirect(target.get_absolute_url())
    return redirect("learning:course_home", slug=lesson.module.course.slug)


@login_required
@require_POST
def quiz_submit(request, slug, pk):
    lesson = get_object_or_404(
        Lesson.objects.select_related("module__course", "quiz"), pk=pk, module__course__slug=slug, kind=Lesson.Kind.QUIZ
    )
    enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
    if lock_reason(lesson, completed_lesson_ids(enrollment)):
        messages.error(request, gettext("Terminez d'abord la leçon précédente."))
        return redirect("learning:course_home", slug=slug)
    quiz = lesson.quiz
    submitted = {}
    for question in quiz.questions.all():
        raw = request.POST.get(f"q{question.pk}", "")
        submitted[question.pk] = int(raw) if raw.isdigit() else None
    try:
        attempt = grade_quiz(enrollment, quiz, submitted)
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect(lesson.get_absolute_url())
    return redirect("learning:quiz_result", slug=slug, attempt_id=attempt.pk)


@login_required
def quiz_result(request, slug, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("quiz__lesson__module__course", "enrollment"),
        pk=attempt_id, enrollment__user=request.user, quiz__lesson__module__course__slug=slug,
    )
    return render(
        request,
        "learning/quiz_result.html",
        {
            "attempt": attempt,
            "lesson": attempt.quiz.lesson,
            "course": attempt.quiz.lesson.module.course,
            "review": quiz_review(attempt),
        },
    )


def lesson_pdf(request, pk):
    """Téléchargement protégé : le PDF d'une leçon n'est jamais exposé par une URL publique."""
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    if not lesson.pdf_file or not can_open_lesson(request.user, lesson):
        raise Http404
    return FileResponse(lesson.pdf_file.open("rb"), content_type="application/pdf")


def _stream_allowed(request, lesson):
    """Accès connecté habituel, ou jeton signé de l'application mobile pour cette leçon."""
    from courses.video import token_allows

    if can_open_lesson(request.user, lesson):
        return True
    uid = token_allows(request.GET.get("t", ""), lesson)
    if uid is None:
        return False
    from django.contrib.auth import get_user_model

    user = get_user_model().objects.filter(pk=uid, is_active=True).first()
    return bool(user and can_open_lesson(user, lesson))


def lesson_video(request, pk):
    """Vidéo téléversée : jamais d'URL publique, lecture partielle (Range) pour l'avance rapide."""
    from courses.video import VIDEO_TYPES, ranged_response

    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    if not lesson.video_file or not _stream_allowed(request, lesson):
        raise Http404
    ext = "." + lesson.video_file.name.lower().rsplit(".", 1)[-1]
    return ranged_response(request, lesson.video_file, VIDEO_TYPES.get(ext, "video/mp4"))


def lesson_captions(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk)
    if not lesson.captions_file or not _stream_allowed(request, lesson):
        raise Http404
    resp = FileResponse(lesson.captions_file.open("rb"), content_type="text/vtt; charset=utf-8")
    resp["Cache-Control"] = "private, max-age=3600"
    return resp


def resource_download(request, pk):
    resource = get_object_or_404(Resource.objects.select_related("lesson__module__course"), pk=pk)
    if not can_open_lesson(request.user, resource.lesson):
        raise Http404
    return FileResponse(resource.file.open("rb"), as_attachment=True, filename=resource.file.name.rsplit("/", 1)[-1])


@login_required
def certificate(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    if not enrollment.is_completed:
        if required_lessons_done(enrollment):
            messages.info(request, gettext("Votre certificat sera disponible quand tous vos devoirs auront été corrigés et réussis."))
        else:
            messages.info(request, gettext("Terminez toutes les leçons obligatoires pour obtenir le certificat."))
        return redirect("learning:course_home", slug=slug)
    return render(request, "learning/certificate.html", {"course": course, "enrollment": enrollment})


def certificate_verify(request, code):
    enrollment = get_object_or_404(Enrollment.all_objects.select_related("user", "course"), certificate_code=code.upper())
    return render(request, "learning/certificate_verify.html", {"enrollment": enrollment})


def path_list(request):
    paths = LearningPath.objects.filter(is_published=True).prefetch_related("steps__course")
    paths = [p for p in paths if p.ordered_courses]
    return render(request, "learning/paths.html", {"paths": paths})


def path_detail(request, slug):
    path = get_object_or_404(LearningPath, slug=slug, is_published=True)
    courses = path.ordered_courses
    enrollments = {}
    if request.user.is_authenticated:
        enrollments = {e.course_id: e for e in Enrollment.objects.filter(user=request.user, course__in=courses)}
    rows, done = [], 0
    for course in courses:
        enr = enrollments.get(course.pk)
        pct = progress_percent(enr) if enr else None
        if enr and enr.is_completed:
            done += 1
        rows.append({"course": course, "enrollment": enr, "percent": pct, "teachers": course_teachers(course)})
    full = path.list_total()
    bundle = path.bundle_price()
    owned_all = bool(courses) and len(enrollments) == len(courses)
    return render(request, "learning/path_detail.html", {
        "path": path, "rows": rows, "done": done, "list_total": full, "bundle": bundle,
        "saving": full - bundle if bundle < full else None, "owned_all": owned_all,
    })


# ---------------------------------------------------------------- devoirs

@login_required
@require_POST
def assignment_submit(request, slug, pk):
    lesson = get_object_or_404(
        Lesson.objects.select_related("module__course", "prerequisite"), pk=pk, module__course__slug=slug,
        kind=Lesson.Kind.ASSIGNMENT,
    )
    enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
    text = request.POST.get("text", "").strip()[:20000]
    if not text:
        messages.error(request, gettext("Écrivez votre réponse avant de l'envoyer."))
        return redirect(lesson.get_absolute_url())
    try:
        submit_assignment(enrollment, lesson, text)
    except LessonLocked as exc:
        messages.error(request, str(exc))
    except ValueError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, gettext("Devoir envoyé. Votre professeur le corrigera."))
    return redirect(lesson.get_absolute_url())


# ------------------------------------------------------- questions et réponses

def _qa_access(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if not request.user.is_authenticated:
        return course, None
    allowed = can_teach_course(request.user, course) or Enrollment.objects.filter(user=request.user, course=course).exists()
    return course, allowed


@login_required
def discussion_list(request, slug):
    course, allowed = _qa_access(request, slug)
    if not allowed:
        messages.error(request, gettext("Les questions sont réservées aux étudiants inscrits."))
        return redirect(course)
    lesson_id = request.GET.get("lecon", "")
    initial = {}
    if lesson_id.isdigit() and Lesson.objects.filter(pk=lesson_id, module__course=course).exists():
        initial["lesson"] = lesson_id
    form = DiscussionForm(request.POST or None, course=course, initial=initial)
    if request.method == "POST" and form.is_valid():
        d = form.save(commit=False)
        d.course, d.user = course, request.user
        d.save()
        for teacher in course_teachers(course):
            if teacher.pk != request.user.pk:
                notify(teacher, Msg("Nouvelle question : %(title)s", title=course.title), d.title[:140],
                       url=reverse("learning:discussion", args=[course.slug, d.pk]))
        messages.success(request, gettext("Question publiée."))
        return redirect("learning:discussion", slug=course.slug, pk=d.pk)
    items = course.discussions.select_related("user", "lesson").prefetch_related("replies")
    return render(request, "learning/discussions.html", {"course": course, "items": items, "form": form})


@login_required
def discussion_detail(request, slug, pk):
    course, allowed = _qa_access(request, slug)
    if not allowed:
        messages.error(request, gettext("Les questions sont réservées aux étudiants inscrits."))
        return redirect(course)
    d = get_object_or_404(Discussion.objects.select_related("user", "lesson"), pk=pk, course=course)
    form = ReplyForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        r = form.save(commit=False)
        r.discussion, r.user = d, request.user
        r.save()
        url = reverse("learning:discussion", args=[course.slug, d.pk])
        if d.user_id != request.user.id:
            notify(d.user, Msg("Réponse à votre question : %(title)s", title=d.title[:80]), r.body[:140], url=url, email=True)
        for teacher in course_teachers(course):
            if teacher.pk not in (request.user.pk, d.user_id):
                notify(teacher, Msg("Nouvelle réponse : %(title)s", title=d.title[:80]), r.body[:140], url=url)
        return redirect(url)
    return render(request, "learning/discussion_detail.html", {"course": course, "d": d, "form": form, "teacher_ids": [t.pk for t in course_teachers(course)]})


# ------------------------------------------------------------ classement

def leaderboard(request):
    from django.contrib.auth import get_user_model
    from .badges import points, user_stats

    rows = []
    for u in get_user_model().objects.filter(show_on_leaderboard=True, is_active=True):
        stats = user_stats(u)
        rows.append({"user": u, "points": points(stats), "lessons": stats["lessons"], "courses": stats["courses"], "streak": stats["streak"]})
    rows = sorted((r for r in rows if r["points"] > 0), key=lambda r: (-r["points"], r["user"].username))[:25]
    return render(request, "learning/leaderboard.html", {"rows": rows})


# -------------------------------------------------------- certificat PDF

@login_required
def certificate_pdf(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    if not enrollment.is_completed or not enrollment.certificate_code:
        raise Http404
    from .certificate_pdf import render_certificate

    pdf = render_certificate(
        name=request.user.get_full_name() or request.user.username,
        course_title=course.title,
        instructor=str(course.instructor),
        date=enrollment.completed_at,
        code=enrollment.certificate_code,
        verify_url=settings.SITE_URL + reverse("learning:certificate_verify", args=[enrollment.certificate_code]),
    )
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="certificat-{enrollment.certificate_code}.pdf"'
    return response
