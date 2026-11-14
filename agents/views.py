from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from core.divisions import Division, division

from . import services
from .models import AIAgent, AIConversation, AIMessage

CATEGORY_TITLES = {"agents": "AI Agents", "copilots": "AI Copilots", "assistants": "AI Assistants", "solutions": "AI Solutions"}


def home(request):
    agents = services.visible_agents(request.user)
    return render(request, "agents/home.html", {"division": division(Division.AI), "agents": agents[:9]})


def agent_list(request, category):
    agents = services.visible_agents(request.user, category=category)
    return render(request, "agents/list.html", {"division": division(Division.AI), "agents": agents, "category": category,
                                                "categories": AIAgent.Category.choices,
                                                "title": CATEGORY_TITLES.get(category, "Batch AI")})


def _agent_or_404(request, slug):
    agent = get_object_or_404(services.visible_agents(request.user).prefetch_related("tools"), slug=slug)
    return agent


def detail(request, slug):
    agent = _agent_or_404(request, slug)
    context = {"division": division(Division.AI), "agent": agent, "plans": agent.product.plans.filter(is_active=True) if agent.product_id else []}
    if request.user.is_authenticated:
        context["conversations"] = AIConversation.objects.filter(user=request.user, agent=agent)[:10]
        context["remaining"] = services.remaining_messages(request.user, agent)
        try:
            services.check_access(request.user, agent)
            context["can_chat"] = True
        except services.AgentAccessDenied as exc:
            context["access_message"] = str(exc)
    return render(request, "agents/detail.html", context)


@login_required
@require_POST
def start(request, slug):
    agent = _agent_or_404(request, slug)
    try:
        conversation = services.start_conversation(request.user, agent)
    except services.AgentAccessDenied as exc:
        messages.error(request, str(exc))
        return redirect(agent)
    first = request.POST.get("message", "").strip()
    if first:
        try:
            services.post_user_message(conversation, first)
        except (services.AgentLimitReached, ValueError) as exc:
            messages.error(request, str(exc))
    return redirect(conversation)


def _conversation(request, slug, pk):
    conversation = get_object_or_404(AIConversation.objects.select_related("agent__model__provider"), pk=pk, agent__slug=slug)
    if conversation.user_id != request.user.pk:
        raise Http404
    return conversation


@login_required
def conversation(request, slug, pk):
    conv = _conversation(request, slug, pk)
    return render(request, "agents/agent_chat.html", {
        "division": division(Division.AI), "agent": conv.agent, "conversation": conv,
        "chat_messages": conv.messages.all(), "remaining": services.remaining_messages(request.user, conv.agent),
        "conversations": AIConversation.objects.filter(user=request.user, agent=conv.agent)[:15],
    })


@login_required
@require_POST
def send(request, slug, pk):
    conv = _conversation(request, slug, pk)
    wants_json = request.headers.get("Accept", "").startswith("application/json")
    try:
        reply = services.post_user_message(conv, request.POST.get("message", ""))
    except (services.AgentAccessDenied, services.AgentLimitReached, ValueError) as exc:
        if wants_json:
            return JsonResponse({"error": str(exc)}, status=400)
        messages.error(request, str(exc))
        return redirect(conv)
    if wants_json:
        reply.refresh_from_db()
        return JsonResponse(_message_json(reply))
    return redirect(conv)


@login_required
def status(request, slug, pk):
    """Interrogé par la page pendant que l'agent répond : renvoie le message demandé."""
    conv = _conversation(request, slug, pk)
    reply = get_object_or_404(AIMessage, pk=request.GET.get("message"), conversation=conv)
    return JsonResponse(_message_json(reply))


def _message_json(message):
    return {"id": message.pk, "role": message.role, "status": message.status, "content": message.content}


@login_required
@require_POST
def delete_conversation(request, slug, pk):
    conv = _conversation(request, slug, pk)
    agent = conv.agent
    conv.delete()
    messages.success(request, _("Conversation supprimée."))
    return redirect(agent)
