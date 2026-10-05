import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import ContactMessage, Subscriber


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "created_at", "handled")
    list_filter = ("handled",)
    search_fields = ("subject", "name", "email", "message")
    readonly_fields = ("name", "email", "subject", "message", "created_at")


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "active", "created_at")
    list_filter = ("active",)
    search_fields = ("email",)
    actions = ["export_csv"]

    @admin.action(description="Exporter les abonnés sélectionnés (CSV)")
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="abonnes.csv"'
        writer = csv.writer(response)
        writer.writerow(["courriel", "actif", "inscrit_le"])
        for sub in queryset:
            writer.writerow([sub.email, sub.active, sub.created_at.isoformat()])
        return response
