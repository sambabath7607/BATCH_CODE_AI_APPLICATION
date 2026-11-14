from django.contrib import admin

from .models import AutomationExecution, ExecutionLog, Integration, Workflow, WorkflowStep


@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "owner", "secret_env", "has_secret", "is_active")
    list_filter = ("kind", "is_active")
    search_fields = ("name", "owner__email")
    raw_id_fields = ("owner",)

    @admin.display(boolean=True, description="Secret")
    def has_secret(self, obj):
        return obj.has_secret


class StepInline(admin.StackedInline):
    model = WorkflowStep
    extra = 0


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "trigger_type", "event_name", "status", "next_run_at", "updated_at")
    list_filter = ("trigger_type", "status", "event_name")
    search_fields = ("name", "owner__email")
    readonly_fields = ("webhook_token", "created_at", "updated_at")
    inlines = [StepInline]
    raw_id_fields = ("owner",)


class LogInline(admin.TabularInline):
    model = ExecutionLog
    extra = 0
    readonly_fields = ("level", "step", "message", "data", "created_at")
    can_delete = False


@admin.register(AutomationExecution)
class AutomationExecutionAdmin(admin.ModelAdmin):
    list_display = ("workflow", "status", "trigger", "attempts", "created_at", "finished_at")
    list_filter = ("status", "trigger")
    date_hierarchy = "created_at"
    readonly_fields = ("workflow", "status", "trigger", "payload", "context", "attempts", "error", "next_retry_at",
                       "started_at", "finished_at", "created_at")
    inlines = [LogInline]
    actions = ["retry_now"]

    @admin.action(description="Relancer maintenant")
    def retry_now(self, request, queryset):
        from .tasks import run_execution_task

        count = 0
        for execution in queryset.filter(status__in=["failed", "retrying"]):
            execution.status = AutomationExecution.Status.RETRYING
            execution.save(update_fields=["status"])
            run_execution_task.delay(execution.pk)
            count += 1
        self.message_user(request, f"{count} exécution(s) relancée(s).")
