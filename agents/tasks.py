"""Traitements IA en tâche de fond (la requête HTTP n'attend jamais le modèle quand Redis est configuré)."""
from celery import shared_task
from django.conf import settings

from .providers import ProviderError

MAX_RETRIES = 2


@shared_task(bind=True, max_retries=MAX_RETRIES)
def generate_reply_task(self, message_id):
    from .models import AIMessage
    from .services import generate_reply

    reply = AIMessage.objects.select_related("conversation").filter(pk=message_id, status=AIMessage.Status.PENDING).first()
    if reply is None:
        return None
    final = settings.CELERY_TASK_ALWAYS_EAGER or self.request.retries >= MAX_RETRIES
    try:
        generate_reply(reply, final_attempt=final)
    except ProviderError as exc:  # erreur passagère : nouvel essai dans 10 s, puis 20 s
        raise self.retry(exc=exc, countdown=10 * (self.request.retries + 1))
    return reply.pk
