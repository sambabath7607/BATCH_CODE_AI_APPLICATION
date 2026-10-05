from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "action", "course", "lesson", "seconds")
    list_filter = ("action",)
    date_hierarchy = "created_at"
