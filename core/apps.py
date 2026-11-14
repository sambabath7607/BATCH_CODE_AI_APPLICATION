from django.apps import AppConfig
from django.db.models.signals import post_save


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "Plateforme (cœur)"

    def ready(self):
        from django.contrib import admin
        from django.contrib.admin.models import LogEntry

        admin.site.site_header = "BATCH CODE IA — Administration"
        admin.site.site_title = "BATCH CODE IA"
        admin.site.index_title = "Plateforme : AI · Software · Automation · Academy"
        # Chaque action faite dans l'administration est aussi copiée dans le journal d'audit.
        post_save.connect(_copy_admin_action, sender=LogEntry, dispatch_uid="core-admin-audit")
        from .images import connect as connect_image_optimization

        connect_image_optimization()


def _copy_admin_action(sender, instance, created, **kwargs):
    if not created:
        return
    from .models import AuditLog

    action = {1: "admin.add", 2: "admin.change", 3: "admin.delete"}.get(instance.action_flag, "admin.action")
    AuditLog.objects.create(actor_id=instance.user_id, action=action,
                            target_type=f"{instance.content_type.app_label}.{instance.content_type.model}" if instance.content_type_id else "",
                            target_id=str(instance.object_id or "")[:64], target_repr=instance.object_repr[:200],
                            data={"message": str(instance.change_message)[:500]})
