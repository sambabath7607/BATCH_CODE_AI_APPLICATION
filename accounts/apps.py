from django.apps import AppConfig
from django.db.models.signals import post_migrate, post_save


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"
    verbose_name = "Comptes et rôles"

    def ready(self):
        from . import roles
        from .models import User

        # Sans « sender » : relancé après chaque application, pour que leurs permissions existent déjà.
        post_migrate.connect(roles.sync_system_roles, dispatch_uid="accounts-sync-roles")
        post_save.connect(_after_user_save, sender=User, dispatch_uid="accounts-user-profile-groups")


def _after_user_save(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    from .models import Profile
    from .roles import sync_staff_groups

    if created:
        Profile.objects.get_or_create(user=instance)
    sync_staff_groups(instance)
