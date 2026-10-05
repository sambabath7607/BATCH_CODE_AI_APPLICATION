from django.utils.translation import gettext_lazy
import secrets
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class ActiveEnrollmentManager(models.Manager):
    """Par défaut, on ne voit pas les accès expirés (abonnement terminé) : la progression reste en base."""

    def get_queryset(self):
        return super().get_queryset().filter(expired_at__isnull=True)


class Enrollment(models.Model):
    """Accès d'un étudiant à un cours acheté, gratuit ou inclus dans son abonnement."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="enrollments")
    order_item = models.OneToOneField(
        "marketplace.OrderItem", null=True, blank=True, on_delete=models.SET_NULL, related_name="enrollment"
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="students_enrollments",
        verbose_name="Professeur choisi",
    )
    via_membership = models.BooleanField(gettext_lazy("Accès par abonnement"), default=False)
    expired_at = models.DateTimeField(null=True, blank=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    certificate_code = models.CharField(max_length=24, blank=True, unique=True, null=True)

    objects = ActiveEnrollmentManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["-enrolled_at"]
        base_manager_name = "all_objects"
        constraints = [
            models.UniqueConstraint(fields=["user", "course"], name="one_enrollment_per_user_per_course"),
        ]

    @property
    def is_completed(self):
        return self.completed_at is not None

    def issue_certificate(self):
        if not self.certificate_code:
            self.certificate_code = secrets.token_hex(8).upper()
        if not self.completed_at:
            self.completed_at = timezone.now()
        self.save(update_fields=["certificate_code", "completed_at"])

    def __str__(self):
        return f"{self.user} → {self.course}"


class LessonProgress(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="progress")
    lesson = models.ForeignKey("courses.Lesson", on_delete=models.CASCADE, related_name="progress")
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    seconds_spent = models.PositiveIntegerField(default=0)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "lesson"], name="one_progress_per_lesson"),
        ]

    def __str__(self):
        return f"{self.enrollment} · {self.lesson} ({'ok' if self.completed else '…'})"


class Quiz(models.Model):
    lesson = models.OneToOneField("courses.Lesson", on_delete=models.CASCADE, related_name="quiz")
    title = models.CharField(max_length=200)
    pass_mark = models.PositiveSmallIntegerField(gettext_lazy("Seuil de réussite (%)"), default=70)

    class Meta:
        verbose_name_plural = "quiz"

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    explanation = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:60]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveSmallIntegerField(help_text=gettext_lazy("Pourcentage de bonnes réponses"))
    passed = models.BooleanField(default=False)
    # {question_id: choice_id ou null}
    answers = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.enrollment.user} · {self.quiz} · {self.score}%"


class LearningPath(models.Model):
    """Suite ordonnée de cours, avec un prix de lot facultatif."""

    title = models.CharField("Titre", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        gettext_lazy("Prix du parcours"), max_digits=8, decimal_places=2, null=True, blank=True,
        help_text=gettext_lazy("Vide = somme des prix des cours."),
    )
    is_published = models.BooleanField(gettext_lazy("Publié"), default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "parcours"

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            base = slugify(self.title)[:200] or "parcours"
            slug, n = base, 2
            while LearningPath.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("learning:path_detail", args=[self.slug])

    @property
    def ordered_courses(self):
        return [pc.course for pc in self.steps.select_related("course", "course__instructor").order_by("order", "id")
                if pc.course.is_published]

    def list_total(self):
        return sum((c.price for c in self.ordered_courses), Decimal("0.00"))

    def bundle_price(self):
        return self.price if self.price is not None else self.list_total()

    def __str__(self):
        return self.title


class PathCourse(models.Model):
    path = models.ForeignKey(LearningPath, on_delete=models.CASCADE, related_name="steps")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="path_steps")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint(fields=["path", "course"], name="one_course_per_path")]


class Submission(models.Model):
    """Devoir rendu par un étudiant, noté ensuite par le professeur."""

    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="submissions")
    lesson = models.ForeignKey("courses.Lesson", on_delete=models.CASCADE, related_name="submissions")
    text = models.TextField(gettext_lazy("Réponse"))
    submitted_at = models.DateTimeField(auto_now=True)
    score = models.PositiveSmallIntegerField(gettext_lazy("Note (sur 100)"), null=True, blank=True)
    feedback = models.TextField(gettext_lazy("Commentaire du professeur"), blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [models.UniqueConstraint(fields=["enrollment", "lesson"], name="one_submission_per_lesson")]

    @property
    def is_graded(self):
        return self.graded_at is not None

    @property
    def pass_mark(self):
        return settings.ASSIGNMENT_PASS_MARK

    @property
    def is_passed(self):
        return self.is_graded and self.score is not None and self.score >= self.pass_mark


class Discussion(models.Model):
    """Question posée par un étudiant à propos d'un cours (ou d'une leçon)."""

    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="discussions")
    lesson = models.ForeignKey("courses.Lesson", null=True, blank=True, on_delete=models.SET_NULL, related_name="discussions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="discussions")
    title = models.CharField("Titre", max_length=160)
    body = models.TextField("Question", max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Reply(models.Model):
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name="replies")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="replies")
    body = models.TextField(gettext_lazy("Réponse"), max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name_plural = gettext_lazy("réponses")


class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="badges")
    code = models.CharField(max_length=30)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["awarded_at"]
        constraints = [models.UniqueConstraint(fields=["user", "code"], name="one_badge_each")]
