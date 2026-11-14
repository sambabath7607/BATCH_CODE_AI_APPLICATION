import json
import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy as _l
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from accounts.security import rate_limited
from core.divisions import Division, division
from core.services import audit

from . import services
from .engine import ACTIONS
from .forms import IntegrationForm, StepFormSet, WorkflowForm
from .integrations.registry import CATALOG
from .models import AutomationExecution, Integration, Workflow

logger = logging.getLogger(__name__)
MAX_HOOK_BODY = 64 * 1024


def _packages():
    from solutions.models import ServicePackage

    return ServicePackage.objects.filter(is_active=True, division=Division.AUTOMATION)


WORKFLOW_EXAMPLES = [
    {"title": _l("Nouvelle demande de devis"), "description": _l("Chaque demande est triée, résumée et transmise à la bonne personne."),
     "steps": [("zap", _l("Déclencheur"), _l("Demande de devis reçue")), ("play", _l("Action"), _l("Enregistrer le contact dans le CRM")),
               ("branch", _l("Condition"), _l("Budget supérieur à 5 000 $ ?")), ("agent", _l("Agent IA"), _l("Résumer le besoin")),
               ("flag", _l("Résultat"), _l("Message Slack à l'équipe commerciale"))]},
    {"title": _l("Paiement reçu"), "description": _l("Facture, remerciement et suivi, sans saisie manuelle."),
     "steps": [("zap", _l("Déclencheur"), _l("Commande payée")), ("play", _l("Action"), _l("Envoyer la facture")),
               ("branch", _l("Condition"), _l("Premier achat ?")), ("agent", _l("Agent IA"), _l("Rédiger un message de bienvenue")),
               ("flag", _l("Résultat"), _l("Courriel au client"))]},
    {"title": _l("Rapport hebdomadaire"), "description": _l("Les chiffres de la semaine, chaque lundi matin."),
     "steps": [("zap", _l("Déclencheur"), _l("Chaque lundi à 8 h")), ("play", _l("Action"), _l("Lire les ventes et les tickets")),
               ("agent", _l("Agent IA"), _l("Rédiger la synthèse")), ("flag", _l("Résultat"), _l("Courriel à la direction"))]},
]


def home(request):
    return render(request, "automation/home.html", {"division": division(Division.AUTOMATION), "catalog": CATALOG,
                                                    "packages": _packages()[:3], "examples": WORKFLOW_EXAMPLES})


def workflows(request):
    context = {"division": division(Division.AUTOMATION), "actions": [(k, v[1]) for k, v in ACTIONS.items()]}
    if request.user.is_authenticated:
        context["workflows"] = Workflow.objects.filter(owner=request.user).prefetch_related("steps")
        context["remaining"] = services.remaining_runs(request.user)
    return render(request, "automation/workflows.html", context)


def integrations(request):
    context = {"division": division(Division.AUTOMATION), "catalog": CATALOG}
    if request.user.is_authenticated:
        context["integrations"] = Integration.objects.filter(owner=request.user)
    return render(request, "automation/integrations.html", context)


def solutions(request):
    return render(request, "automation/solutions.html", {"division": division(Division.AUTOMATION), "packages": _packages()})


# ------------------------------------------------------------------ espace de l'utilisateur

def _own_workflow(request, pk):
    return get_object_or_404(Workflow, pk=pk, owner=request.user)


@login_required
def workflow_edit(request, pk=None):
    workflow = _own_workflow(request, pk) if pk else Workflow(owner=request.user)
    form = WorkflowForm(request.POST or None, instance=workflow)
    formset = StepFormSet(request.POST or None, instance=workflow, form_kwargs={"owner": request.user})
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        workflow = form.save()
        formset.instance = workflow
        formset.save()
        if workflow.trigger_type == Workflow.Trigger.SCHEDULE and workflow.next_run_at is None:
            services.schedule_next(workflow)
        audit("automation.workflow.saved", actor=request.user, target=workflow, request=request)
        messages.success(request, _("Workflow enregistré."))
        return redirect(workflow)
    return render(request, "automation/workflow_form.html", {"division": division(Division.AUTOMATION), "form": form,
                                                             "formset": formset, "workflow": workflow})


@login_required
def workflow_detail(request, pk):
    workflow = _own_workflow(request, pk)
    return render(request, "automation/workflow_detail.html", {
        "division": division(Division.AUTOMATION), "workflow": workflow, "steps": workflow.steps.select_related("integration"),
        "executions": workflow.executions.all()[:20], "remaining": services.remaining_runs(request.user),
    })


@login_required
@require_POST
def workflow_run(request, pk):
    workflow = _own_workflow(request, pk)
    try:
        payload = json.loads(request.POST.get("payload") or "{}")
        if not isinstance(payload, dict):
            raise ValueError
    except ValueError:
        messages.error(request, _("Données de test : un objet JSON est attendu."))
        return redirect(workflow)
    try:
        execution = services.trigger(workflow, "manual", payload)
    except (services.QuotaReached, services.WorkflowInactive) as exc:
        messages.error(request, str(exc))
        return redirect(workflow)
    messages.success(request, _("Workflow lancé."))
    return redirect("automation:execution", pk=execution.pk)


@login_required
@require_POST
def workflow_toggle(request, pk):
    workflow = _own_workflow(request, pk)
    workflow.status = Workflow.Status.PAUSED if workflow.status == Workflow.Status.ACTIVE else Workflow.Status.ACTIVE
    workflow.save(update_fields=["status", "updated_at"])
    return redirect(workflow)


@login_required
@require_POST
def workflow_delete(request, pk):
    workflow = _own_workflow(request, pk)
    audit("automation.workflow.deleted", actor=request.user, target=workflow, request=request)
    workflow.delete()
    messages.success(request, _("Workflow supprimé."))
    return redirect("automation:workflows")


@login_required
def execution_detail(request, pk):
    execution = get_object_or_404(AutomationExecution.objects.select_related("workflow"), pk=pk, workflow__owner=request.user)
    return render(request, "automation/execution_detail.html", {"division": division(Division.AUTOMATION), "execution": execution,
                                                                "logs": execution.logs.select_related("step")})


@login_required
def integration_edit(request, pk=None):
    integration = get_object_or_404(Integration, pk=pk, owner=request.user) if pk else Integration(owner=request.user)
    form = IntegrationForm(request.POST or None, instance=integration)
    if request.method == "POST" and form.is_valid():
        form.save()
        audit("automation.integration.saved", actor=request.user, target=form.instance, request=request)
        messages.success(request, _("Intégration enregistrée."))
        return redirect("automation:integrations")
    return render(request, "automation/integration_form.html", {"division": division(Division.AUTOMATION), "form": form,
                                                                "integration": integration})


# ------------------------------------------------------------------ webhook entrant

@csrf_exempt
@require_POST
def hook(request, token):
    """Déclenche un workflow « webhook ». Le jeton (long et aléatoire) identifie le workflow ; la signature HMAC
    (en-tête X-Batch-Signature: sha256=…) est vérifiée si elle est envoyée, et obligatoire si le workflow l'exige."""
    workflow = Workflow.objects.filter(webhook_token=token, trigger_type=Workflow.Trigger.WEBHOOK).select_related("owner").first()
    if workflow is None:
        return JsonResponse({"error": "not_found"}, status=404)
    if len(request.body) > MAX_HOOK_BODY:
        return JsonResponse({"error": "payload_too_large"}, status=413)
    signature = request.headers.get("X-Batch-Signature", "")
    if (signature or workflow.require_signature) and not services.verify_signature(workflow, request.body, signature):
        return HttpResponseForbidden("signature invalide")
    if rate_limited("workflow-hook", f"wf-{workflow.pk}"):
        return JsonResponse({"error": "rate_limited"}, status=429)
    try:
        payload = json.loads(request.body or b"{}") if request.body else {}
    except ValueError:
        payload = {"raw": request.body.decode("utf-8", "replace")[:5000]}
    if not isinstance(payload, dict):
        payload = {"data": payload}
    try:
        execution = services.trigger(workflow, "webhook", payload)
    except services.WorkflowInactive:
        return JsonResponse({"error": "inactive"}, status=409)
    except services.QuotaReached:
        return JsonResponse({"error": "quota"}, status=429)
    return JsonResponse({"execution": execution.pk, "status": execution.status}, status=202)
