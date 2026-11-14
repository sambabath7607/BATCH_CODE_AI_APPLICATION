from django.contrib import admin

from .models import QuoteRequest, ServicePackage


@admin.register(ServicePackage)
class ServicePackageAdmin(admin.ModelAdmin):
    list_display = ("name", "division", "price", "deposit_percent", "delivery_days", "is_featured", "is_active", "position")
    list_filter = ("division", "is_active", "is_featured")
    list_editable = ("price", "deposit_percent", "is_active", "is_featured", "position")
    search_fields = ("name", "summary")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ("created_at", "name", "email", "company", "division", "package", "budget", "status", "estimated_value")
    list_filter = ("status", "division", "budget")
    list_editable = ("status", "estimated_value")
    search_fields = ("name", "email", "company", "message")
    readonly_fields = ("created_at", "user")
    date_hierarchy = "created_at"
    list_select_related = ("package",)
