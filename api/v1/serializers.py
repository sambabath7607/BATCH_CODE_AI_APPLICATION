"""Sérialiseurs de l'API v1 (validation des entrées, champs exposés). Jamais de secret ni de donnée d'un autre compte."""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from agents.models import AIAgent, AIConversation, AIMessage
from automation.models import AutomationExecution, ExecutionLog, Integration, Workflow, WorkflowStep
from billing.models import Invoice, Order, OrderItem, Payment, Subscription, SubscriptionPlan
from catalog.models import Product, ProductFeature
from courses.models import Course
from notifications.models import Notification

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "role", "roles", "email_verified", "date_joined")
        read_only_fields = ("id", "username", "email", "role", "roles", "email_verified", "date_joined")

    def get_roles(self, obj):
        from accounts.roles import user_roles

        return sorted(user_roles(obj))


class RegisterSerializer(serializers.Serializer):
    username = serializers.RegexField(r"^[\w.@+-]{3,150}$")
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=150)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Un compte existe déjà avec ce courriel.")
        return value

    def validate(self, data):
        validate_password(data["password"], User(username=data["username"], email=data["email"]))
        return data

    def create(self, data):
        return User.objects.create_user(data["username"], data["email"], data["password"], first_name=data.get("first_name", ""))


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductFeature
        fields = ("title", "description", "icon")


class PlanSerializer(serializers.ModelSerializer):
    product = serializers.SlugRelatedField(slug_field="slug", read_only=True)

    class Meta:
        model = SubscriptionPlan
        fields = ("slug", "name", "division", "product", "description", "price", "currency", "interval", "trial_days", "features",
                  "ai_messages_per_month", "automation_runs_per_month", "grants_academy")


class ProductSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    features = FeatureSerializer(many=True, read_only=True)
    url = serializers.CharField(source="get_absolute_url", read_only=True)

    class Meta:
        model = Product
        fields = ("slug", "name", "division", "product_type", "category", "tagline", "description", "status", "website_url",
                  "docs_url", "price_from", "pricing_note", "current_version", "features", "url")


class CourseSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    instructor = serializers.StringRelatedField()
    url = serializers.CharField(source="get_absolute_url", read_only=True)

    class Meta:
        model = Course
        fields = ("id", "slug", "title", "subtitle", "category", "level", "price", "instructor", "url")


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ("description", "unit_price", "quantity", "amount")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ("id", "number", "status", "kind", "subtotal", "tax_amount", "total", "currency", "created_at", "paid_at", "items")


class PaymentSerializer(serializers.ModelSerializer):
    invoice = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = ("id", "kind", "status", "source", "division", "amount", "refunded_amount", "currency", "description", "created_at", "invoice")

    def get_invoice(self, obj):
        invoice = getattr(obj, "invoice", None)
        return {"number": invoice.number, "pdf": f"/billing/factures/{invoice.number}.pdf"} if invoice else None


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = ("id", "plan", "status", "current_period_end", "cancel_at_period_end", "started_at", "canceled_at")


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = ("number", "subtotal", "tax_amount", "total", "currency", "issued_at")


class AgentSerializer(serializers.ModelSerializer):
    url = serializers.CharField(source="get_absolute_url", read_only=True)

    class Meta:
        model = AIAgent
        fields = ("slug", "name", "category", "tagline", "description", "icon", "status", "access", "starter_prompts", "url")


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = ("id", "role", "status", "content", "created_at")


class ConversationSerializer(serializers.ModelSerializer):
    agent = serializers.SlugRelatedField(slug_field="slug", read_only=True)

    class Meta:
        model = AIConversation
        fields = ("id", "agent", "title", "created_at", "updated_at")


class MessageInputSerializer(serializers.Serializer):
    content = serializers.CharField(max_length=4000, trim_whitespace=True)


class StepSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowStep
        fields = ("id", "position", "name", "kind", "action", "integration", "config", "condition_field", "condition_operator",
                  "condition_value", "on_false")


class WorkflowSerializer(serializers.ModelSerializer):
    steps = StepSerializer(many=True, read_only=True)
    webhook_url = serializers.CharField(read_only=True)

    class Meta:
        model = Workflow
        fields = ("id", "name", "description", "trigger_type", "schedule_minutes", "event_name", "status", "max_retries",
                  "require_signature", "webhook_url", "steps", "created_at", "updated_at")
        read_only_fields = ("created_at", "updated_at")


class ExecutionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExecutionLog
        fields = ("level", "message", "step", "created_at")


class ExecutionSerializer(serializers.ModelSerializer):
    logs = ExecutionLogSerializer(many=True, read_only=True)

    class Meta:
        model = AutomationExecution
        fields = ("id", "workflow", "status", "trigger", "payload", "attempts", "error", "next_retry_at", "started_at", "finished_at",
                  "created_at", "logs")


class IntegrationSerializer(serializers.ModelSerializer):
    has_secret = serializers.BooleanField(read_only=True)

    class Meta:
        model = Integration
        fields = ("id", "name", "kind", "config", "is_active", "has_secret", "created_at")
        read_only_fields = ("created_at",)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "kind", "title", "body", "url", "is_read", "created_at")
