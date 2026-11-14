from django.conf import settings
from django.core.mail import send_mail
from django.utils import translation

from .i18n import Msg, localize_url, render_for, user_language
from .models import Notification

__all__ = ["notify", "send_localized_mail", "Msg"]


def notify(user, title, body="", url="", kind=Notification.Kind.INFO, email=False):
    """Crée une notification interne et, au besoin, envoie aussi un courriel, dans la langue du destinataire."""
    title, body = render_for(user, title, body)
    note = Notification.objects.create(user=user, title=title, body=body, url=url, kind=kind)
    if email and user.email:
        link = f"\n\n{settings.SITE_URL}{localize_url(url, user_language(user))}" if url else ""
        # Envoi en tâche de fond (Celery) : la page n'attend pas le serveur de courriel ; nouvel essai en cas d'erreur réseau.
        from core.tasks import send_email_task

        send_email_task.delay(f"Batch Code IA · {title}", f"{body}{link}".strip() or title, [user.email])
    from .push import send_push

    send_push(user, title, body, url)
    return note


def send_localized_mail(language, recipients, subject, body):
    """Courriel dont `subject` et `body` sont des fonctions sans argument évaluées dans la langue voulue."""
    with translation.override(language if language in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE):
        send_mail(str(subject()), str(body()), settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=True)
