"""Batch Automation : déclencher un workflow (manuel, webhook, événement), quotas d'exécutions, résumé d'utilisation."""
import hashlib
import hmac
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from . import engine
from .models import AutomationExecution, Workflow


class QuotaReached(Exception):
    pass


class WorkflowInactive(Exception):
    pass


def runs_this_month(user):
    start = timezone.localtime().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return AutomationExecution.objects.filter(workflow__owner=user, created_at__gte=start).count()


def remaining_runs(user):
    """Exécutions restantes ce mois-ci (None = illimité : équipe, ou abonnement sans plafond)."""
    from billing.access import monthly_quota

    if user.has_role("staff"):
        return None
    quota = monthly_quota(user, "automation_runs_per_month")
    if quota is None:
        return None
    limit = quota or settings.AUTOMATION_FREE_RUNS_PER_MONTH
    return max(0, limit - runs_this_month(user))


def trigger(workflow, source, payload=None, check_status=True):
    if check_status and workflow.status != Workflow.Status.ACTIVE and source != "manual":
        raise WorkflowInactive("Ce workflow n'est pas actif.")
    remaining = remaining_runs(workflow.owner)
    if remaining is not None and remaining <= 0:
        raise QuotaReached("Quota mensuel d'exécutions atteint.")
    return engine.start(workflow, source, payload)


def verify_signature(workflow, body, signature):
    """Signature « sha256=<hex> » = HMAC-SHA256(corps de la requête, secret du workflow)."""
    expected = "sha256=" + hmac.new(workflow.webhook_secret.encode(), body, hashlib.sha256).hexdigest()
    return bool(signature) and hmac.compare_digest(expected, signature)


def emit(event_name, payload, user=None):
    """Événement de la plateforme : déclenche les workflows actifs abonnés à cet événement.
    Workflows de l'équipe : tous les événements ; workflows d'un client : seulement les siens."""
    from django.db.models import Q

    owners = Q(owner__is_staff=True) | Q(owner__role__in=["staff", "admin", "superadmin"])
    if user is not None and getattr(user, "pk", None):
        owners |= Q(owner=user)
    started = []
    for workflow in Workflow.objects.filter(status=Workflow.Status.ACTIVE, trigger_type=Workflow.Trigger.EVENT,
                                            event_name=event_name).filter(owners).select_related("owner"):
        try:
            started.append(trigger(workflow, f"event:{event_name}", payload))
        except (QuotaReached, WorkflowInactive):
            continue
    return started


def schedule_next(workflow, now=None):
    now = now or timezone.now()
    workflow.next_run_at = now + timedelta(minutes=max(1, workflow.schedule_minutes or 60))
    workflow.save(update_fields=["next_run_at"])
