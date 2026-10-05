from django.conf import settings
from django.db import models
from django.utils import timezone


class Conversation(models.Model):
    """Fil privé entre un étudiant et son professeur, pour une formation."""

    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="conversations")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations_as_student")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations_as_teacher")
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-last_message_at"]
        constraints = [models.UniqueConstraint(fields=["course", "student", "teacher"], name="one_thread_per_pair_and_course")]

    def other(self, user):
        return self.teacher if user.pk == self.student_id else self.student

    def is_member(self, user):
        return user.is_authenticated and user.pk in (self.student_id, self.teacher_id)

    def unread_for(self, user):
        return self.messages.filter(read_at__isnull=True).exclude(sender=user).count()

    def __str__(self):
        return f"{self.student} ↔ {self.teacher} · {self.course}"


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_messages")
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at", "id"]
