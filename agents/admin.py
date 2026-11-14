from django.contrib import admin
from django.db.models import Sum

from .models import AgentConfiguration, AgentKnowledge, AgentTool, AIAgent, AIConversation, AIMessage, AIModel, AIProvider, AIUsage


@admin.register(AIProvider)
class AIProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "api_key_env", "configured", "is_active")
    list_filter = ("kind", "is_active")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(boolean=True, description="Clé présente")
    def configured(self, obj):
        return obj.is_configured


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ("name", "provider", "model_id", "input_cost_per_mtok", "output_cost_per_mtok", "is_active")
    list_filter = ("provider", "is_active")
    search_fields = ("name", "model_id")


@admin.register(AgentTool)
class AgentToolAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "handler", "is_active")
    prepopulated_fields = {"slug": ("name",)}


class ConfigurationInline(admin.StackedInline):
    model = AgentConfiguration
    can_delete = False


class KnowledgeInline(admin.StackedInline):
    model = AgentKnowledge
    extra = 0


@admin.register(AIAgent)
class AIAgentAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "model", "status", "access", "product", "position")
    list_filter = ("category", "status", "access", "model__provider")
    list_editable = ("status", "access", "position")
    search_fields = ("name", "tagline", "description")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("tools",)
    inlines = [ConfigurationInline, KnowledgeInline]
    list_select_related = ("model", "product")


class MessageInline(admin.TabularInline):
    model = AIMessage
    extra = 0
    readonly_fields = ("role", "status", "content", "tool_calls", "created_at")
    can_delete = False


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "agent", "updated_at")
    list_filter = ("agent",)
    search_fields = ("title", "user__email")
    inlines = [MessageInline]
    raw_id_fields = ("user",)


@admin.register(AIUsage)
class AIUsageAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "agent", "model", "input_tokens", "output_tokens", "cost", "latency_ms", "success")
    list_filter = ("success", "agent", "model")
    date_hierarchy = "created_at"
    list_select_related = ("user", "agent", "model")

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]

    def has_add_permission(self, request):
        return False

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)
        try:
            qs = response.context_data["cl"].queryset
            response.context_data["title"] = f"Consommation IA — coût total affiché : {qs.aggregate(t=Sum('cost'))['t'] or 0:.4f} $"
        except (AttributeError, KeyError):
            pass
        return response
