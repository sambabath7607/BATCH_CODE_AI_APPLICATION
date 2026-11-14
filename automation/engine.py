"""Moteur de Batch Automation.

    Workflow → déclencheur (manuel, planifié, webhook, événement) → étapes dans l'ordre :
        - Action    : exécute une action (courriel, requête HTTP, message Slack/Discord, appel d'API, agent IA, valeur…)
        - Condition : teste un champ du contexte ; si faux → arrêter, ou sauter l'étape suivante
    Chaque étape écrit dans le journal. Une erreur passagère programme une nouvelle tentative (attente croissante).

Contexte disponible dans les paramètres : {{ payload.champ }} (données du déclencheur), {{ steps.N.champ }}
(résultat de l'étape N), {{ vars.nom }} (valeurs posées par l'action set_value), {{ workflow.name }}.
"""
import logging
import re
from datetime import timedelta

from django.db.models import F
from django.utils import timezone

from .integrations.base import IntegrationError
from .integrations.http import UnsafeURL
from .integrations.registry import get_integration
from .models import AutomationExecution, ExecutionLog, Workflow, WorkflowStep

logger = logging.getLogger(__name__)
PLACEHOLDER = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}")
BACKOFF_MINUTES = (1, 5, 30, 120)


class StepError(Exception):
    def __init__(self, message, retryable=False):
        super().__init__(message)
        self.retryable = retryable


# ------------------------------------------------------------------ contexte et gabarits

def lookup(context, path):
    value = context
    for part in path.split("."):
        if isinstance(value, dict):
            value = value.get(part)
        elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            return None
    return value


def render(value, context):
    """Remplace {{ chemin }} dans les textes (récursif pour les dict/listes). Aucun code n'est exécuté."""
    if isinstance(value, str):
        whole = PLACEHOLDER.fullmatch(value.strip())
        if whole:  # « {{ payload.total }} » seul : on garde le type (nombre, liste…)
            found = lookup(context, whole.group(1))
            return found if found is not None else ""
        return PLACEHOLDER.sub(lambda m: "" if lookup(context, m.group(1)) is None else str(lookup(context, m.group(1))), value)
    if isinstance(value, dict):
        return {k: render(v, context) for k, v in value.items()}
    if isinstance(value, list):
        return [render(v, context) for v in value]
    return value


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def evaluate(step, context):
    value = lookup(context, step.condition_field)
    expected = render(step.condition_value, context)
    op = step.condition_operator
    if op == WorkflowStep.Operator.EXISTS:
        return value not in (None, "")
    if op == WorkflowStep.Operator.NOT_EXISTS:
        return value in (None, "")
    if op == WorkflowStep.Operator.EQUALS:
        return str(value) == str(expected)
    if op == WorkflowStep.Operator.NOT_EQUALS:
        return str(value) != str(expected)
    if op == WorkflowStep.Operator.CONTAINS:
        return value is not None and str(expected).lower() in str(value).lower()
    if op in (WorkflowStep.Operator.GT, WorkflowStep.Operator.LT):
        a, b = _number(value), _number(expected)
        if a is None or b is None:
            return False
        return a > b if op == WorkflowStep.Operator.GT else a < b
    raise StepError(f"Opérateur inconnu : {op}")


# ------------------------------------------------------------------ actions

def _action_integration(step, params, context):
    try:
        return get_integration(step.integration).execute(step.action, params)
    except UnsafeURL as exc:
        raise StepError(str(exc), retryable=False) from exc
    except IntegrationError as exc:
        raise StepError(str(exc), retryable=exc.retryable) from exc
    except OSError as exc:  # réseau, SMTP
        raise StepError(f"Erreur réseau : {exc}", retryable=True) from exc


def _action_send_email(step, params, context):
    if step.integration is None:
        from .integrations.base import EmailIntegration

        return EmailIntegration(None).execute("send_email", params)
    return _action_integration(step, params, context)


def _action_set_value(step, params, context):
    context.setdefault("vars", {}).update(params)
    return dict(params)


def _action_log(step, params, context):
    return {"message": str(params.get("message", ""))[:500]}


def _action_ai_agent(step, params, context):
    """Demande une réponse à un agent Batch AI (ex. résumer, classer, rédiger) ; le texte va dans le contexte."""
    from agents.models import AIAgent, AIUsage
    from agents.providers import CompletionRequest, ProviderError, get_provider
    from agents.services import build_system_prompt

    agent = AIAgent.objects.select_related("model__provider").filter(slug=params.get("agent")).first()
    if agent is None:
        raise StepError("Agent introuvable (paramètre « agent »).")
    request = CompletionRequest(model_id=agent.model.model_id, system=build_system_prompt(agent),
                                messages=[{"role": "user", "content": str(params.get("prompt", ""))[:8000]}],
                                max_tokens=int(params.get("max_tokens", 2000)))
    try:
        result = get_provider(agent.model.provider).complete(request)
    except ProviderError as exc:
        raise StepError(str(exc), retryable=exc.retryable) from exc
    AIUsage.objects.create(user=context.get("_owner"), agent=agent, model=agent.model, input_tokens=result.input_tokens,
                           output_tokens=result.output_tokens, cost=agent.model.cost(result.input_tokens, result.output_tokens))
    return {"text": result.text}


ACTIONS = {
    "send_email": (_action_send_email, "Envoyer un courriel (to, subject, body)"),
    "http_request": (_action_integration, "Requête HTTP / webhook (url, method, json)"),
    "post_message": (_action_integration, "Message Slack ou Discord (text)"),
    "api_call": (_action_integration, "Appel d'API Google, Microsoft ou CRM (method, path, json)"),
    "ai_agent": (_action_ai_agent, "Réponse d'un agent Batch AI (agent, prompt)"),
    "set_value": (_action_set_value, "Poser des valeurs dans le contexte"),
    "log": (_action_log, "Écrire dans le journal (message)"),
}


# ------------------------------------------------------------------ exécution

def log(execution, message, level=ExecutionLog.Level.INFO, step=None, **data):
    ExecutionLog.objects.create(execution=execution, step=step, level=level, message=str(message)[:500], data=data)


def start(workflow, trigger, payload=None):
    """Crée une exécution et la lance en tâche de fond. Renvoie l'exécution."""
    from .tasks import run_execution_task

    execution = AutomationExecution.objects.create(workflow=workflow, trigger=trigger, payload=payload or {})
    run_execution_task.delay(execution.pk)
    return execution


def run(execution):
    """Exécute toutes les étapes. Sans danger si appelée deux fois (une exécution terminée n'est pas rejouée)."""
    updated = AutomationExecution.objects.filter(pk=execution.pk, status__in=[AutomationExecution.Status.PENDING,
                                                                             AutomationExecution.Status.RETRYING]
                                                 ).update(status=AutomationExecution.Status.RUNNING, attempts=F("attempts") + 1,
                                                          started_at=timezone.now())
    if not updated:
        return execution
    execution.refresh_from_db()
    workflow = execution.workflow
    context = {"payload": execution.payload, "steps": {}, "vars": {}, "workflow": {"name": workflow.name, "id": workflow.pk},
               "_owner": workflow.owner}
    log(execution, f"Tentative {execution.attempts} : {workflow.name}")
    skip_next = False
    try:
        for step in workflow.steps.select_related("integration"):
            if skip_next:
                skip_next = False
                log(execution, "Étape sautée", step=step)
                continue
            if step.kind == WorkflowStep.Kind.CONDITION:
                ok = evaluate(step, context)
                context["steps"][str(step.position)] = {"result": ok}
                log(execution, f"Condition « {step.condition_field} {step.get_condition_operator_display()} "
                               f"{step.condition_value} » : {'vraie' if ok else 'fausse'}", step=step)
                if not ok and step.on_false == WorkflowStep.OnFalse.STOP:
                    return _finish(execution, AutomationExecution.Status.STOPPED, context)
                skip_next = not ok
                continue
            handler = ACTIONS.get(step.action)
            if handler is None:
                raise StepError(f"Action inconnue : {step.action}")
            params = render(step.config or {}, context)
            output = handler[0](step, params, context)
            context["steps"][str(step.position)] = output if isinstance(output, dict) else {"result": output}
            log(execution, f"Action « {step.action} » réussie", step=step)
    except StepError as exc:
        return _fail(execution, context, str(exc), exc.retryable)
    except Exception as exc:  # erreur imprévue : journalisée, nouvelle tentative
        logger.exception("Workflow %s : erreur imprévue", workflow.pk)
        return _fail(execution, context, f"Erreur imprévue : {exc.__class__.__name__}", True)
    return _finish(execution, AutomationExecution.Status.SUCCEEDED, context)


def _clean_context(context):
    return {k: v for k, v in context.items() if not k.startswith("_")}


def _finish(execution, status, context):
    execution.status, execution.context, execution.finished_at = status, _clean_context(context), timezone.now()
    execution.next_retry_at = None
    execution.save(update_fields=["status", "context", "finished_at", "next_retry_at"])
    log(execution, f"Terminée : {execution.get_status_display()}")
    return execution


def _fail(execution, context, message, retryable):
    workflow = execution.workflow
    execution.error, execution.context = message[:2000], _clean_context(context)
    if retryable and execution.attempts <= workflow.max_retries:
        delay = BACKOFF_MINUTES[min(execution.attempts - 1, len(BACKOFF_MINUTES) - 1)]
        execution.status, execution.next_retry_at = AutomationExecution.Status.RETRYING, timezone.now() + timedelta(minutes=delay)
        log(execution, f"Échec : {message}. Nouvelle tentative dans {delay} min.", level=ExecutionLog.Level.WARNING)
    else:
        execution.status, execution.finished_at, execution.next_retry_at = AutomationExecution.Status.FAILED, timezone.now(), None
        log(execution, f"Échec définitif : {message}", level=ExecutionLog.Level.ERROR)
        _notify_failure(execution)
    execution.save(update_fields=["status", "error", "context", "next_retry_at", "finished_at"])
    return execution


def _notify_failure(execution):
    from notifications.services import Msg, notify

    notify(execution.workflow.owner, Msg("Workflow en échec"),
           Msg("Le workflow « %(name)s » a échoué : %(error)s", name=execution.workflow.name, error=execution.error[:200]),
           url=execution.workflow.get_absolute_url(), email=True)


def due_scheduled(now=None):
    """Workflows planifiés actifs dont l'heure est arrivée (ou jamais lancés)."""
    from django.db.models import Q

    now = now or timezone.now()
    return Workflow.objects.filter(status=Workflow.Status.ACTIVE, trigger_type=Workflow.Trigger.SCHEDULE,
                                   schedule_minutes__isnull=False).filter(Q(next_run_at__isnull=True) | Q(next_run_at__lte=now))
