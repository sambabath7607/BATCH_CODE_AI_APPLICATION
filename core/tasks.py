"""Tâches de fond communes (courriels, commandes planifiées, nettoyage)."""
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.core.management import call_command
from django.utils import timezone

# Seules ces commandes peuvent être lancées par Celery Beat.
ALLOWED_COMMANDS = {"send_reminders", "pay_instructors", "send_live_reminders", "cloturer_sessions"}


@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=3)
def send_email_task(subject, body, recipients, from_email=None):
    """Envoie un courriel hors de la requête HTTP (nouvelle tentative en cas d'erreur réseau)."""
    return send_mail(subject, body, from_email or settings.DEFAULT_FROM_EMAIL, list(recipients), fail_silently=False)


@shared_task
def run_management_command(name, *args):
    if name not in ALLOWED_COMMANDS:
        raise ValueError(f"Commande non autorisée : {name}")
    call_command(name, *args)
    return name


@shared_task
def purge_old_logs(days=180):
    """Supprime les traces techniques anciennes (le journal d'audit est gardé un an)."""
    from accounts.models import LoginFailure
    from automation.models import ExecutionLog

    from .models import AuditLog

    now = timezone.now()
    removed = LoginFailure.objects.filter(created_at__lt=now - timedelta(days=2)).delete()[0]
    removed += ExecutionLog.objects.filter(created_at__lt=now - timedelta(days=days)).delete()[0]
    removed += AuditLog.objects.filter(created_at__lt=now - timedelta(days=365)).delete()[0]
    return removed
