from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.services import audit

from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_code", "user", "course", "completed_at", "verify_link")
    search_fields = ("certificate_code", "user__email", "user__username", "course__title")
    date_hierarchy = "completed_at"
    list_select_related = ("user", "course")
    readonly_fields = ("user", "course", "certificate_code", "completed_at", "enrolled_at")
    fields = readonly_fields
    actions = ["revoke"]

    @admin.display(description="Vérification")
    def verify_link(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">{}</a>',
                           reverse("learning:certificate_verify", args=[obj.certificate_code]), "page publique")

    def has_add_permission(self, request):
        return False

    @admin.action(description="Révoquer le certificat (l'inscription reste)")
    def revoke(self, request, queryset):
        for cert in queryset:
            audit("academy.certificate.revoked", actor=request.user, target=cert, code=cert.certificate_code)
        count = queryset.update(certificate_code=None, completed_at=None)
        self.message_user(request, f"{count} certificat(s) révoqué(s).")
