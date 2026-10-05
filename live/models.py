from django.utils.translation import gettext_lazy
import secrets
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


def _room():
    return secrets.token_urlsafe(16)


class LiveSession(models.Model):
    """Séance en direct (classe) ou créneau de rendez-vous individuel, donnée par un professeur de la formation."""

    class Kind(models.TextChoices):
        GROUP = "group", gettext_lazy("Classe en direct")
        ONE = "one", gettext_lazy("Rendez-vous individuel")

    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="live_sessions")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="live_sessions")
    kind = models.CharField(max_length=5, choices=Kind.choices, default=Kind.GROUP)
    title = models.CharField(max_length=140)
    description = models.TextField(blank=True, max_length=1000)
    starts_at = models.DateTimeField(db_index=True)
    duration_minutes = models.PositiveSmallIntegerField(default=60)
    capacity = models.PositiveIntegerField(null=True, blank=True, help_text=gettext_lazy("Vide = illimité (un rendez-vous individuel : 1)."))
    room = models.CharField(max_length=40, unique=True, default=_room, editable=False)
    will_record = models.BooleanField(gettext_lazy("Cette séance sera enregistrée"), default=False)
    recording_file = models.FileField(upload_to="live/recordings/", blank=True)
    recording_url = models.URLField(blank=True)
    recording_added_at = models.DateTimeField(null=True, blank=True)
    cancelled = models.BooleanField(default=False)
    reminded = models.BooleanField(default=False, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]

    @property
    def ends_at(self):
        return self.starts_at + timedelta(minutes=self.duration_minutes)

    @property
    def max_seats(self):
        return 1 if self.kind == self.Kind.ONE else self.capacity

    def seats_left(self):
        if self.max_seats is None:
            return None
        return max(0, self.max_seats - self.bookings.count())

    @property
    def has_recording(self):
        return bool(self.recording_file or self.recording_url)

    def is_open(self, now=None):
        """Salle ouverte 15 min avant le début jusqu'à 30 min après la fin."""
        now = now or timezone.now()
        return not self.cancelled and self.starts_at - timedelta(minutes=15) <= now <= self.ends_at + timedelta(minutes=30)

    def __str__(self):
        return f"{self.title} · {self.starts_at:%Y-%m-%d %H:%M}"


class LiveBooking(models.Model):
    session = models.ForeignKey(LiveSession, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="live_bookings")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["session", "user"], name="one_booking_per_user")]
