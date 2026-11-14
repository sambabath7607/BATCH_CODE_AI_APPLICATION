"""Tâches de fond (Celery + Redis).

Sans REDIS_URL, les tâches s'exécutent immédiatement dans le processus web (CELERY_TASK_ALWAYS_EAGER) :
le même code fonctionne en local et sur un petit serveur sans Redis.

Lancer en production (ou avec docker compose) :
    celery -A config worker -l info
    celery -A config beat -l info
"""
import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("batchcodeia")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# Tâches planifiées (Celery Beat). Les commandes existantes (cron) restent utilisables à la main.
app.conf.beat_schedule = {
    "workflows-planifies": {"task": "automation.tasks.run_scheduled_workflows", "schedule": 60.0},
    "workflows-relances": {"task": "automation.tasks.retry_failed_executions", "schedule": 300.0},
    "abonnements-expires": {"task": "billing.tasks.expire_ended_subscriptions", "schedule": crontab(minute=15)},
    "abonnements-synchro-stripe": {"task": "billing.tasks.sync_subscriptions_from_stripe", "schedule": crontab(hour=4, minute=0)},
    # Pont YouTube Uploader : rattrapage quotidien, après la synchronisation Stripe
    "pont-youtube-uploader": {"task": "billing.tasks.sync_youtube_bridges", "schedule": crontab(hour=4, minute=30)},
    "rappels-etudiants": {"task": "core.tasks.run_management_command", "schedule": crontab(hour=9, minute=0),
                          "args": ("send_reminders",)},
    "versements-professeurs": {"task": "core.tasks.run_management_command", "schedule": crontab(hour=6, minute=30),
                               "args": ("pay_instructors",)},
    "nettoyage-journaux": {"task": "core.tasks.purge_old_logs", "schedule": crontab(hour=3, minute=0)},
}
app.conf.beat_schedule.update({
    "rappels-seances-direct": {"task": "core.tasks.run_management_command", "schedule": crontab(minute="*/10"),
                               "args": ("send_live_reminders",)},
    "cloture-sessions-formation": {"task": "core.tasks.run_management_command", "schedule": crontab(hour=1, minute=0),
                                   "args": ("cloturer_sessions",)},
})
