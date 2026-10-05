from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class BatchCodeUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_active", "date_joined")
    list_filter = ("role", "is_active", "is_staff")
    fieldsets = UserAdmin.fieldsets + (("Plateforme", {"fields": ("role", "bio", "email_verified", "show_on_leaderboard", "totp_enabled")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Plateforme", {"fields": ("email", "role")}),)
