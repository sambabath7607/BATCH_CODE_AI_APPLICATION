from django.utils.translation import gettext_lazy
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Avg
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = gettext_lazy("catégories")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", gettext_lazy("Débutant")
        INTERMEDIATE = "intermediate", gettext_lazy("Intermédiaire")
        ADVANCED = "advanced", gettext_lazy("Avancé")

    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="courses_taught"
    )
    category = models.ForeignKey(
        Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="courses"
    )
    title = models.CharField("Titre", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    subtitle = models.CharField("Sous-titre", max_length=250, blank=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(gettext_lazy("Image de la formation"), upload_to="courses/covers/", blank=True)
    level = models.CharField(max_length=14, choices=Level.choices, default=Level.BEGINNER)
    price = models.DecimalField("Prix", max_digits=8, decimal_places=2, default=Decimal("0.00"))
    is_published = models.BooleanField(gettext_lazy("Publié"), default=False)
    in_subscription = models.BooleanField(
        gettext_lazy("Inclus dans l'abonnement « Notions de base »"), default=False,
        help_text=gettext_lazy("Les abonnés y accèdent sans l'acheter. Aucun professeur n'est choisi et la plateforme garde les revenus de l'abonnement."),
    )

    class Review(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        PENDING = "pending", gettext_lazy("En attente de validation")
        APPROVED = "approved", gettext_lazy("Validé")
        REJECTED = "rejected", gettext_lazy("Refusé")

    review_status = models.CharField("Validation", max_length=10, choices=Review.choices, default=Review.DRAFT)
    review_note = models.CharField(gettext_lazy("Remarque de l'équipe"), max_length=400, blank=True)
    position = models.PositiveIntegerField(
        gettext_lazy("Position"), default=0, db_index=True,
        help_text=gettext_lazy("Ordre d'affichage sur le site : 1 en premier. Si une autre formation a déjà ce numéro, "
                               "elle prend l'ancien numéro de celle-ci (les deux s'échangent)."),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "cours"
            slug, n = base, 2
            while Course.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        if not self.position:  # nouvelle formation (ou sans numéro) : à la fin de la liste
            self.position = (Course.objects.exclude(pk=self.pk).aggregate(m=models.Max("position"))["m"] or 0) + 1
        elif self.pk:
            ancienne = Course.objects.filter(pk=self.pk).values_list("position", flat=True).first()
            if ancienne and ancienne != self.position:
                # le numéro est pris par une autre formation : elle reçoit l'ancien numéro de celle-ci (échange)
                Course.objects.filter(position=self.position).exclude(pk=self.pk).update(position=ancienne)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("courses:detail", args=[self.slug])

    @property
    def cover_url(self):
        """Adresse de l'image de couverture (servie par une vue : media/ n'est pas public), ou chaîne vide."""
        if not self.cover_image:
            return ""
        return f"{reverse('courses:cover', args=[self.slug])}?v={int(self.updated_at.timestamp())}"

    @property
    def is_free(self):
        return Decimal(str(self.price)) <= 0

    @property
    def average_rating(self):
        value = self.reviews.aggregate(avg=Avg("rating"))["avg"]
        return round(value, 1) if value else None

    @property
    def student_count(self):
        return self.enrollments.count()

    @property
    def lesson_count(self):
        return Lesson.objects.filter(module__course=self).count()

    def __str__(self):
        return self.title


class Module(models.Model):
    """Section d'un cours. Un module obligatoire doit être terminé pour finir le cours."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    is_required = models.BooleanField("Obligatoire", default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.course.title} · {self.title}"


class Lesson(models.Model):
    class Kind(models.TextChoices):
        TEXT = "text", "Texte"
        VIDEO = "video", gettext_lazy("Vidéo")
        PDF = "pdf", "PDF"
        QUIZ = "quiz", "Quiz"
        CODE = "code", gettext_lazy("Exercice de code")
        ASSIGNMENT = "devoir", gettext_lazy("Devoir noté")

    class Language(models.TextChoices):
        PYTHON = "python", "Python"
        JAVASCRIPT = "javascript", "JavaScript"
        HTML = "html", "HTML"
        CSS = "css", "CSS"
        SQL = "sql", "SQL (SQLite)"

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    kind = models.CharField(max_length=6, choices=Kind.choices, default=Kind.TEXT)
    content = models.TextField("Contenu texte", blank=True)
    video_url = models.URLField(gettext_lazy("Lien vidéo"), blank=True)
    pdf_file = models.FileField("Fichier PDF", upload_to="lessons/pdf/", blank=True)
    video_file = models.FileField(gettext_lazy("Fichier vidéo"), upload_to="lessons/video/", blank=True)
    captions_file = models.FileField("Sous-titres (.vtt)", upload_to="lessons/captions/", blank=True)
    captions_lang = models.CharField(gettext_lazy("Langue des sous-titres"), max_length=5, default="fr", blank=True)
    mux_asset_id = models.CharField(max_length=64, blank=True, editable=False)
    mux_playback_id = models.CharField(max_length=64, blank=True, editable=False)
    mux_status = models.CharField(max_length=12, blank=True, editable=False)  # processing / ready / errored
    transcript_status = models.CharField(max_length=12, blank=True, editable=False)  # processing / ready / failed
    code_language = models.CharField("Langage", max_length=10, choices=Language.choices, default=Language.PYTHON)
    starter_code = models.TextField(gettext_lazy("Code de départ"), blank=True)
    code_context = models.TextField(
        gettext_lazy("Contexte de l'exercice"), blank=True,
        help_text=gettext_lazy("CSS : la page HTML à mettre en forme. SQL : les instructions qui créent les tables et leurs données."),
    )
    expected_output = models.TextField(gettext_lazy("Résultat attendu"), blank=True, help_text=gettext_lazy("Facultatif : si le programme affiche exactement ce texte, l'étudiant voit un message de réussite."))
    order = models.PositiveIntegerField(default=0)
    is_preview = models.BooleanField(gettext_lazy("Aperçu gratuit"), default=False)
    prerequisite = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="unlocks",
        help_text=gettext_lazy("Leçon à terminer avant d'ouvrir celle-ci."),
    )

    class Meta:
        ordering = ["module__order", "order", "id"]

    @property
    def transcript(self):
        """Texte des sous-titres (WebVTT) sans minutage : transcription lisible sous la vidéo."""
        if not self.captions_file:
            return ""
        from .transcribe import vtt_to_text

        try:
            with self.captions_file.open("rb") as fh:
                return vtt_to_text(fh.read(1024 * 1024 + 1).decode("utf-8", "replace"))
        except (OSError, ValueError):
            return ""

    @property
    def course(self):
        return self.module.course

    def get_absolute_url(self):
        return reverse("learning:lesson", args=[self.course.slug, self.pk])

    def __str__(self):
        return self.title


class Resource(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="resources")
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="lessons/resources/")

    def __str__(self):
        return self.title


class Review(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["course", "user"], name="one_review_per_user_per_course"),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1) & models.Q(rating__lte=5), name="review_rating_1_to_5"
            ),
        ]

    def __str__(self):
        return f"{self.user} → {self.course} ({self.rating}/5)"


class CourseTeacher(models.Model):
    """Professeur qui postule (ou est accepté) pour donner des leçons d'une formation."""

    class Status(models.TextChoices):
        PENDING = "pending", gettext_lazy("En attente")
        ACCEPTED = "accepted", gettext_lazy("Accepté")
        REJECTED = "rejected", gettext_lazy("Refusé")

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="teacher_links")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teaching_links")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    message = models.TextField(gettext_lazy("Message de candidature"), blank=True, max_length=1500)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["course", "teacher"], name="one_application_per_teacher")]

    def __str__(self):
        return f"{self.teacher} → {self.course} ({self.get_status_display()})"


def course_teachers(course):
    """Professeurs disponibles pour cette formation : le responsable (s'il enseigne) et les professeurs acceptés."""
    users = []
    lead = course.instructor
    if lead.role == "instructor" or (lead.is_superuser and course.teacher_links.filter(teacher=lead).exists()):
        users.append(lead)
    for link in course.teacher_links.filter(status=CourseTeacher.Status.ACCEPTED).select_related("teacher"):
        if link.teacher_id != lead.pk:
            users.append(link.teacher)
    return users
