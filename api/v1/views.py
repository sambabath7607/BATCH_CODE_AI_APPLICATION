"""API REST v1, organisée par domaine : auth, users, products, courses, orders, payments, subscriptions, agents,
automation, notifications. Authentification : jeton Bearer (POST /api/v1/auth/login/) ou session du site.

- Permissions : lecture publique du catalogue ; tout le reste exige un compte, et ne montre que ses propres données.
- Pagination : ?page=N&page_size=M (100 au plus).
- Filtres : voir chaque vue (ex. /products/?division=software&type=saas&q=video).
- Limitation du débit : réglages REST_FRAMEWORK (DEFAULT_THROTTLE_RATES).
"""
import stripe
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied, Throttled, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.permissions import HasRole, IsOwner
from agents import services as agent_services
from agents.models import AIConversation
from api.views import LoginView, LogoutView
from automation import services as automation_services
from automation.models import AutomationExecution, Integration, Workflow
from billing import services as billing_services
from billing.models import Invoice, Order, Payment, Subscription, SubscriptionPlan
from courses.models import Course
from notifications.models import Notification

from . import serializers as s
from .exceptions import Conflict, ServiceUnavailable, V1Mixin


class Pagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class V1View(V1Mixin):
    pagination_class = Pagination
    permission_classes = [permissions.IsAuthenticated]


# ------------------------------------------------------------------ auth

class AuthLoginView(V1Mixin, LoginView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class AuthLogoutView(V1Mixin, LogoutView):
    pass


class AuthRegisterView(V1Mixin, generics.CreateAPIView):
    """Inscription : renvoie un jeton directement (même limitation que le site : SIGNUP_LIMIT_PER_HOUR par adresse IP)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    serializer_class = s.RegisterSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def create(self, request, *args, **kwargs):
        from accounts.security import client_ip, rate_limited
        from api.models import ApiToken

        if rate_limited("signup", client_ip(request)):
            raise Throttled(detail="Trop d'inscriptions depuis cette adresse. Réessayez plus tard.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        from accounts.security import send_verification_email

        send_verification_email(user)
        return Response({"token": ApiToken.issue(user, "api-v1"), "user": s.UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class MeView(V1View, generics.RetrieveUpdateAPIView):
    serializer_class = s.UserSerializer

    def get_object(self):
        return self.request.user


# ------------------------------------------------------------------ users (équipe)

class UserViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Liste des comptes : réservée à l'équipe. Filtres : ?q=, ?role=."""

    serializer_class = s.UserSerializer
    permission_classes = [HasRole.for_roles("staff")]

    def get_queryset(self):
        from django.contrib.auth import get_user_model

        qs = get_user_model().objects.order_by("-date_joined").prefetch_related("extra_roles")
        q = self.request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(username__icontains=q) | Q(email__icontains=q))
        if self.request.query_params.get("role"):
            qs = qs.filter(role=self.request.query_params["role"])
        return qs


# ------------------------------------------------------------------ catalogue (public)

class ProductViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Filtres : ?division=, ?type=, ?category=<slug>, ?q=."""

    serializer_class = s.ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        from catalog.services import list_products

        p = self.request.query_params
        return list_products(p.get("division") or None, p.get("type") or None, p.get("category") or None,
                             (p.get("q") or "").strip()[:80] or None)

    @action(detail=True)
    def plans(self, request, slug=None):
        product = self.get_object()
        return Response(s.PlanSerializer(product.plans.filter(is_active=True), many=True).data)


class CourseViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Formations publiées. Filtres : ?q=, ?category=<slug>, ?level=, ?free=1."""

    serializer_class = s.CourseSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        p = self.request.query_params
        qs = Course.objects.filter(is_published=True).select_related("category", "instructor").order_by("-created_at")
        if p.get("q"):
            qs = qs.filter(Q(title__icontains=p["q"][:80]) | Q(subtitle__icontains=p["q"][:80]))
        if p.get("category"):
            qs = qs.filter(category__slug=p["category"])
        if p.get("level"):
            qs = qs.filter(level=p["level"])
        if p.get("free") == "1":
            qs = qs.filter(price=0)
        return qs


# ------------------------------------------------------------------ commerce (données du compte)

class OrderViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Commandes de la plateforme du compte. Filtre : ?status=paid."""

    serializer_class = s.OrderSerializer

    def get_queryset(self):
        qs = Order.objects.filter(user=self.request.user).prefetch_related("items")
        if self.request.query_params.get("status"):
            qs = qs.filter(status=self.request.query_params["status"])
        return qs


class PaymentViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Historique des paiements du compte (avec la facture). Filtre : ?kind=renewal."""

    serializer_class = s.PaymentSerializer

    def get_queryset(self):
        qs = Payment.objects.filter(user=self.request.user).select_related("invoice")
        if self.request.query_params.get("kind"):
            qs = qs.filter(kind=self.request.query_params["kind"])
        return qs


class InvoiceViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    serializer_class = s.InvoiceSerializer
    lookup_field = "number"

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)


class PlanViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Plans d'abonnement proposés (public). Filtre : ?division=."""

    serializer_class = s.PlanSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        qs = SubscriptionPlan.objects.filter(is_active=True).select_related("product")
        if self.request.query_params.get("division"):
            qs = qs.filter(division=self.request.query_params["division"])
        return qs


class SubscriptionViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Abonnements du compte. POST /subscriptions/checkout/ {"plan": "<slug>"} → adresse de paiement Stripe ;
    POST /subscriptions/<id>/cancel/ et /resume/."""

    serializer_class = s.SubscriptionSerializer

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user).select_related("plan__product")

    @action(detail=False, methods=["post"])
    def checkout(self, request):
        plan = get_object_or_404(SubscriptionPlan, slug=str(request.data.get("plan", "")), is_active=True)
        try:
            url = billing_services.start_subscription_checkout(request.user, plan)
        except ValueError as exc:
            raise Conflict(str(exc))
        except (billing_services.PaymentNotConfigured, stripe.StripeError):
            raise ServiceUnavailable("Le paiement n'est pas disponible pour le moment.")
        return Response({"checkout_url": url}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        sub = self.get_object()
        if not sub.is_active:
            raise Conflict("Cet abonnement n'est pas actif.")
        try:
            billing_services.cancel_subscription(sub, at_period_end=True)
        except (billing_services.PaymentNotConfigured, stripe.StripeError):
            raise ServiceUnavailable()
        return Response(self.get_serializer(sub).data)

    @action(detail=True, methods=["post"])
    def resume(self, request, pk=None):
        sub = self.get_object()
        if not sub.cancel_at_period_end:
            raise Conflict("Cet abonnement n'est pas en cours d'annulation.")
        try:
            billing_services.resume_subscription(sub)
        except (billing_services.PaymentNotConfigured, stripe.StripeError):
            raise ServiceUnavailable()
        return Response(self.get_serializer(sub).data)


# ------------------------------------------------------------------ Batch AI

class AgentViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Agents disponibles (public). Filtre : ?category=agents|copilots|assistants|solutions.
    POST /agents/<slug>/conversations/ {"content": "…"} démarre une conversation."""

    serializer_class = s.AgentSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return agent_services.visible_agents(self.request.user, category=self.request.query_params.get("category") or None)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def conversations(self, request, slug=None):
        agent = self.get_object()
        try:
            conversation = agent_services.start_conversation(request.user, agent)
        except agent_services.AgentAccessDenied as exc:
            raise PermissionDenied(str(exc))
        data = {"conversation": s.ConversationSerializer(conversation).data}
        if request.data.get("content"):
            data["reply"] = _post_message(conversation, request.data)
        return Response(data, status=status.HTTP_201_CREATED)


def _post_message(conversation, data):
    serializer = s.MessageInputSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    try:
        reply = agent_services.post_user_message(conversation, serializer.validated_data["content"])
    except agent_services.AgentAccessDenied as exc:
        raise PermissionDenied(str(exc))
    except agent_services.AgentLimitReached as exc:
        raise Throttled(detail=str(exc))
    except ValueError as exc:
        raise ValidationError({"content": [str(exc)]})
    reply.refresh_from_db()
    return s.AIMessageSerializer(reply).data


class ConversationViewSet(V1View, mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet):
    """Conversations du compte. GET /conversations/<id>/messages/ ; POST /conversations/<id>/messages/ {"content": "…"}
    (la réponse arrive avec status « pending » puis « done » : relire le message)."""

    serializer_class = s.ConversationSerializer

    def get_queryset(self):
        qs = AIConversation.objects.filter(user=self.request.user).select_related("agent")
        if self.request.query_params.get("agent"):
            qs = qs.filter(agent__slug=self.request.query_params["agent"])
        return qs

    @action(detail=True, methods=["get", "post"])
    def messages(self, request, pk=None):
        conversation = self.get_object()
        if request.method == "POST":
            return Response(_post_message(conversation, request.data), status=status.HTTP_201_CREATED)
        page = self.paginate_queryset(conversation.messages.all())
        return self.get_paginated_response(s.AIMessageSerializer(page, many=True).data)


# ------------------------------------------------------------------ Batch Automation

class WorkflowViewSet(V1View, viewsets.ModelViewSet):
    """Workflows du compte (création, lecture, modification, suppression). POST /workflows/<id>/run/ {"payload": {…}}."""

    serializer_class = s.WorkflowSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        qs = Workflow.objects.filter(owner=self.request.user).prefetch_related("steps")
        if self.request.query_params.get("status"):
            qs = qs.filter(status=self.request.query_params["status"])
        return qs

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def run(self, request, pk=None):
        workflow = self.get_object()
        payload = request.data.get("payload", {})
        if not isinstance(payload, dict):
            raise ValidationError({"payload": ["Un objet JSON est attendu."]})
        try:
            execution = automation_services.trigger(workflow, "api", payload, check_status=False)
        except automation_services.QuotaReached as exc:
            raise Throttled(detail=str(exc))
        execution.refresh_from_db()
        return Response(s.ExecutionSerializer(execution).data, status=status.HTTP_202_ACCEPTED)


class ExecutionViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Exécutions des workflows du compte, avec leur journal. Filtres : ?workflow=<id>, ?status=failed."""

    serializer_class = s.ExecutionSerializer

    def get_queryset(self):
        p = self.request.query_params
        qs = AutomationExecution.objects.filter(workflow__owner=self.request.user).prefetch_related("logs")
        if p.get("workflow"):
            qs = qs.filter(workflow_id=p["workflow"])
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        return qs


class IntegrationViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Intégrations du compte (les secrets ne sont jamais renvoyés)."""

    serializer_class = s.IntegrationSerializer

    def get_queryset(self):
        return Integration.objects.filter(owner=self.request.user)


# ------------------------------------------------------------------ notifications

class NotificationViewSet(V1View, viewsets.ReadOnlyModelViewSet):
    """Notifications du compte. Filtre : ?unread=1. POST /notifications/read-all/."""

    serializer_class = s.NotificationSerializer

    def get_queryset(self):
        qs = Notification.objects.filter(user=self.request.user)
        if self.request.query_params.get("unread") == "1":
            qs = qs.filter(is_read=False)
        return qs

    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        note = self.get_object()
        note.is_read = True
        note.save(update_fields=["is_read"])
        return Response(self.get_serializer(note).data)

    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request):
        count = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({"updated": count})


class RootView(V1Mixin, APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        base = request.build_absolute_uri("/api/v1/")
        return Response({"version": "v1", "endpoints": {name: base + name + "/" for name in (
            "auth/login", "auth/register", "auth/logout", "users/me", "users", "products", "courses", "orders", "payments",
            "invoices", "subscriptions", "plans", "agents", "conversations", "automation/workflows", "automation/executions",
            "automation/integrations", "notifications")}})


__all__ = ["NotFound"]
