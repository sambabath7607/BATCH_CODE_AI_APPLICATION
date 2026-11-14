from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """Journal d'audit : qui a fait quoi, sur quel objet, depuis quelle adresse. Jamais modifié après écriture."""

    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                              related_name="audit_logs", verbose_name="Auteur")
    action = models.CharField("Action", max_length=80, db_index=True)
    target_type = models.CharField("Type d'objet", max_length=80, blank=True)
    target_id = models.CharField("Identifiant", max_length=64, blank=True)
    target_repr = models.CharField("Objet", max_length=200, blank=True)
    ip = models.GenericIPAddressField("Adresse IP", null=True, blank=True)
    data = models.JSONField("Détails", default=dict, blank=True)
    created_at = models.DateTimeField("Date", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "entrée du journal d'audit"
        verbose_name_plural = "journal d'audit"
        indexes = [models.Index(fields=["target_type", "target_id"])]

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.action} {self.target_repr}"
