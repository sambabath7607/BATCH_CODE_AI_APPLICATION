"""Tâches de fond de Batch Automation : exécution, workflows planifiés, nouvelles tentatives."""
from celery import shared_task
from django.utils import timezone


@shared_task
def run_execution_task(execution_id):
    from . import engine
    from .models import AutomationExecution

    execution = AutomationExecution.objects.select_related("workflow__owner").filter(pk=execution_id).first()
    if execution:
        engine.run(execution)
    return execution_id


@shared_task
def run_scheduled_workflows():
    """Toutes les minutes (Celery Beat) : lance les workflows planifiés arrivés à échéance."""
    from . import engine, services

    count = 0
    for workflow in engine.due_scheduled().select_related("owner"):
        services.schedule_next(workflow)
        try:
            services.trigger(workflow, "schedule")
            count += 1
        except (services.QuotaReached, services.WorkflowInactive):
            continue
    return count


@shared_task
def retry_failed_executions():
    """Toutes les 5 minutes : relance les exécutions dont la nouvelle tentative est arrivée à échéance."""
    from .models import AutomationExecution

    due = AutomationExecution.objects.filter(status=AutomationExecution.Status.RETRYING, next_retry_at__lte=timezone.now())
    ids = list(due.values_list("pk", flat=True)[:200])
    for pk in ids:
        run_execution_task.delay(pk)
    return len(ids)
