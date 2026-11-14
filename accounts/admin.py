from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Profile, Role, User


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0


@admin.register(User)
class BatchCodeUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_active", "date_joined")
    list_filter = ("role", "is_active", "is_staff", "extra_roles")
    fieldsets = UserAdmin.fieldsets + (("Plateforme", {"fields": ("role", "extra_roles", "bio", "email_verified", "show_on_leaderboard", "totp_enabled")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Plateforme", {"fields": ("email", "role")}),)
    filter_horizontal = UserAdmin.filter_horizontal + ("extra_roles",)
    inlines = [ProfileInline]

    def get_readonly_fields(self, request, obj=None):
        # Seul un superutilisateur peut donner les droits de superutilisateur ou de membre de l'équipe.
        fields = list(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser:
            fields += ["is_superuser", "is_staff", "user_permissions", "groups"]
        return fields

    def save_model(self, request, obj, form, change):
        from core.services import audit

        if not request.user.is_superuser and obj.role in User.STAFF_ROLES:
            original = User.objects.filter(pk=obj.pk).values_list("role", flat=True).first()
            if original != obj.role:
                from django.core.exceptions import PermissionDenied

                raise PermissionDenied("Seul un superutilisateur peut nommer un membre de l'équipe.")
        super().save_model(request, obj, form, change)
        audit("admin.user.saved", actor=request.user, target=obj, request=request, role=obj.role)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_system", "group")
    readonly_fields = ("is_system", "group", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")

    def has_delete_permission(self, request, obj=None):
        return not (obj and obj.is_system) and super().has_delete_permission(request, obj)
