from django.utils.translation import gettext_lazy
from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """Journal d'activité : alimente les tableaux de bord et le suivi du temps passé."""

    class Action(models.TextChoices):
        SIGNUP = "signup", "Inscription"
        VIEW_COURSE = "view_course", gettext_lazy("Consultation d'un cours")
        PURCHASE = "purchase", "Achat"
        OPEN_LESSON = "open_lesson", gettext_lazy("Ouverture d'une leçon")
        COMPLETE_LESSON = "complete_lesson", gettext_lazy("Leçon terminée")
        QUIZ_ATTEMPT = "quiz_attempt", gettext_lazy("Tentative de quiz")
        COMPLETE_COURSE = "complete_course", gettext_lazy("Cours terminé")
        AI_REQUEST = "ai_request", gettext_lazy("Requête Batch AI")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="activity"
    )
    action = models.CharField(max_length=20, choices=Action.choices)
    course = models.ForeignKey("courses.Course", null=True, blank=True, on_delete=models.CASCADE, related_name="activity")
    lesson = models.ForeignKey("courses.Lesson", null=True, blank=True, on_delete=models.CASCADE, related_name="activity")
    seconds = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_action_display()} · {self.user} · {self.created_at:%Y-%m-%d %H:%M}"
