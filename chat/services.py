"""Messagerie directe : qui peut écrire à qui, envoi, lecture."""
from django.utils.translation import gettext
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from learning.models import Enrollment
from notifications.services import Msg, notify

from .models import Conversation, Message

MAX_PER_HOUR = 30
MAX_LENGTH = 2000


class ChatError(ValueError):
    """Message destiné à l'utilisateur."""


def can_chat(student, teacher, course):
    """L'étudiant est inscrit et `teacher` est son professeur (ou le responsable si aucun n'a été choisi)."""
    enrollment = Enrollment.objects.filter(user=student, course=course).first()
    if enrollment is None or student.pk == teacher.pk:
        return False
    if enrollment.teacher_id:
        return enrollment.teacher_id == teacher.pk
    return course.instructor_id == teacher.pk


def open_conversation(user, course, other=None):
    """Étudiant : fil avec son professeur. Professeur : `other` = l'étudiant."""
    if other is None:  # l'utilisateur est l'étudiant
        enrollment = Enrollment.objects.filter(user=user, course=course).select_related("teacher").first()
        teacher = (enrollment.teacher if enrollment and enrollment.teacher_id else course.instructor) if enrollment else None
        student = user
    else:
        student, teacher = other, user
    if teacher is None or not can_chat(student, teacher, course):
        raise ChatError(gettext("Vous ne pouvez pas écrire à cette personne pour cette formation."))
    conv, _ = Conversation.objects.get_or_create(course=course, student=student, teacher=teacher)
    return conv


@transaction.atomic
def send(conversation, sender, body):
    body = (body or "").strip()
    if not body:
        raise ChatError(gettext("Écrivez un message."))
    if len(body) > MAX_LENGTH:
        raise ChatError(gettext("Message trop long (maximum %(max_length)s caractères).") % {"max_length": MAX_LENGTH})
    if not conversation.is_member(sender):
        raise ChatError("Conversation introuvable.")
    if not can_chat(conversation.student, conversation.teacher, conversation.course):
        raise ChatError(gettext("Cette conversation est fermée : l'inscription à la formation n'est plus active."))
    since = timezone.now() - timedelta(hours=1)
    if Message.objects.filter(sender=sender, created_at__gte=since).count() >= MAX_PER_HOUR:
        raise ChatError(gettext("Trop de messages envoyés. Réessayez dans un moment."))
    msg = Message.objects.create(conversation=conversation, sender=sender, body=body)
    conversation.last_message_at = msg.created_at
    conversation.save(update_fields=["last_message_at"])
    recipient = conversation.other(sender)
    notify(recipient, Msg("Nouveau message de %(user)s", user=sender.username), body[:120],
           url=f"/messages/{conversation.pk}/", email=conversation.messages.count() == 1)
    return msg


def mark_read(conversation, user):
    conversation.messages.filter(read_at__isnull=True).exclude(sender=user).update(read_at=timezone.now())


def conversations_for(user):
    from django.db.models import Q

    return (Conversation.objects.filter(Q(student=user) | Q(teacher=user))
            .select_related("course", "student", "teacher"))
