from django.utils.translation import gettext
from django.urls import reverse
from rest_framework import serializers

from courses.models import Course, Lesson, Module, Resource
from learning.models import Enrollment, Question, QuizAttempt, Submission
from learning.services import completed_lesson_ids, progress_percent
from marketplace.models import Order, OrderItem


class LessonSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "title", "kind", "order", "is_preview")


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSummarySerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ("id", "title", "order", "is_required", "lessons")


class CourseListSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    instructor = serializers.StringRelatedField()
    level_label = serializers.CharField(source="get_level_display", read_only=True)

    class Meta:
        model = Course
        fields = (
            "id", "slug", "title", "subtitle", "category", "instructor", "level", "level_label",
            "price", "average_rating", "student_count", "lesson_count", "cover_url",
        )


class CourseDetailSerializer(CourseListSerializer):
    modules = ModuleSerializer(many=True, read_only=True)
    teachers = serializers.SerializerMethodField()

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ("description", "modules", "teachers")

    def get_teachers(self, obj):
        """Professeurs entre lesquels l'étudiant choisit à l'achat."""
        from courses.models import course_teachers
        return [{"id": u.pk, "name": str(u), "bio": u.bio[:300]} for u in course_teachers(obj)]


class ResourceSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = ("id", "title", "url")

    def get_url(self, obj):
        return reverse("learning:resource_download", args=[obj.pk])


class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ("text", "submitted_at", "score", "feedback", "graded_at")


class MeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    role = serializers.CharField()
    email_verified = serializers.BooleanField()


class LessonDetailSerializer(serializers.ModelSerializer):
    pdf_url = serializers.SerializerMethodField()
    resources = ResourceSerializer(many=True, read_only=True)
    submission = serializers.SerializerMethodField()
    video = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = (
            "id", "title", "kind", "content", "video_url", "video", "pdf_url", "is_preview", "prerequisite", "resources",
            "code_language", "starter_code", "submission",
        )

    def get_submission(self, obj):
        user = self.context.get("user")
        if obj.kind != Lesson.Kind.ASSIGNMENT or user is None or not user.is_authenticated:
            return None
        sub = Submission.objects.filter(enrollment__user=user, lesson=obj).first()
        return SubmissionSerializer(sub).data if sub else None

    def get_video(self, obj):
        """Vidéo à lire : lien externe, fichier du serveur (adresse à jeton temporaire) ou flux Mux signé."""
        from courses.video import mux_enabled, signed_playback_token, stream_token

        user = self.context.get("user")
        if obj.kind != Lesson.Kind.VIDEO:
            return None
        if obj.mux_status == "ready" and obj.mux_playback_id and mux_enabled():
            token = signed_playback_token(obj.mux_playback_id)
            return {"type": "mux", "url": f"https://stream.mux.com/{obj.mux_playback_id}.m3u8?token={token}"}
        if obj.video_file and user is not None and user.is_authenticated:
            token = stream_token(user, obj)
            data = {"type": "file", "url": f"{reverse('learning:lesson_video', args=[obj.pk])}?t={token}",
                    "transcript": obj.transcript}
            if obj.captions_file:
                data["captions_url"] = f"{reverse('learning:lesson_captions', args=[obj.pk])}?t={token}"
                data["captions_lang"] = obj.captions_lang or "fr"
            return data
        if obj.video_url:
            return {"type": "url", "url": obj.video_url}
        return None

    def get_pdf_url(self, obj):
        return reverse("learning:lesson_pdf", args=[obj.pk]) if obj.pdf_file else None


class InstructorCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ("id", "slug", "title", "subtitle", "category", "level", "price", "description", "is_published")
        read_only_fields = ("slug", "is_published")

    def validate_price(self, value):
        if value < 0 or (0 < value < 1):
            raise serializers.ValidationError(gettext("Le prix doit être 0 (gratuit) ou au moins 1,00."))
        return value


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)
    percent = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ("id", "course", "enrolled_at", "completed_at", "certificate_code", "percent")

    def get_percent(self, obj):
        return progress_percent(obj)


class EnrollmentDetailSerializer(EnrollmentSerializer):
    """Ajoute le plan du cours et les leçons terminées (écran « mon cours » de l'application)."""

    modules = serializers.SerializerMethodField()
    done_lesson_ids = serializers.SerializerMethodField()

    class Meta(EnrollmentSerializer.Meta):
        fields = EnrollmentSerializer.Meta.fields + ("modules", "done_lesson_ids")

    def get_modules(self, obj):
        return ModuleSerializer(obj.course.modules.prefetch_related("lessons"), many=True).data

    def get_done_lesson_ids(self, obj):
        return sorted(completed_lesson_ids(obj))


class OrderItemSerializer(serializers.ModelSerializer):
    course = serializers.StringRelatedField()

    class Meta:
        model = OrderItem
        fields = ("course", "price")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    number = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = ("id", "number", "status", "total", "currency", "created_at", "paid_at", "items")


class QuizQuestionSerializer(serializers.ModelSerializer):
    """Questions d'un quiz SANS l'indication de la bonne réponse."""

    choices = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ("id", "text", "choices")

    def get_choices(self, obj):
        return [{"id": c.pk, "text": c.text} for c in obj.choices.all()]


class QuizAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizAttempt
        fields = ("id", "score", "passed", "created_at")
