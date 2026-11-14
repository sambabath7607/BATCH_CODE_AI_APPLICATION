"""Support client : tickets et réponses (client ↔ équipe)."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class SupportTicket(models.Model):
    class Category(models.TextChoices):
        BILLING = "billing", _("Facturation et paiement")
        TECHNICAL = "technical", _("Problème technique")
        COURSE = "course", _("Formation")
        PRODUCT = "product", _("Logiciel ou agent IA")
        AUTOMATION = "automation", _("Automatisation")
        OTHER = "other", _("Autre")

    class Priority(models.TextChoices):
        LOW = "low", _("Basse")
        NORMAL = "normal", _("Normale")
        HIGH = "high", _("Haute")
        URGENT = "urgent", _("Urgente")

    class Status(models.TextChoices):
        OPEN = "open", _("Ouvert")
        WAITING = "waiting", _("En attente de votre réponse")
        ANSWERED = "answered", _("Répondu")
        CLOSED = "closed", _("Fermé")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="support_tickets")
    subject = models.CharField(_("Sujet"), max_length=200)
    category = models.CharField(_("Catégorie"), max_length=12, choices=Category.choices, default=Category.OTHER)
    priority = models.CharField(_("Priorité"), max_length=8, choices=Priority.choices, default=Priority.NORMAL)
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.OPEN, db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.SET_NULL, related_name="tickets",
                                verbose_name=_("Produit"))
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name="assigned_tickets", verbose_name=_("Assigné à"))
    created_at = models.DateTimeField(_("Ouvert le"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Mis à jour"), auto_now=True, db_index=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = _("ticket de support")
        verbose_name_plural = _("tickets de support")
        indexes = [models.Index(fields=["user", "-updated_at"])]

    @property
    def number(self):
        return f"T-{self.pk:05d}"

    def get_absolute_url(self):
        return reverse("support:detail", args=[self.pk])

    def __str__(self):
        return f"{self.number} {self.subject}"


class TicketMessage(models.Model):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="ticket_messages")
    body = models.TextField(_("Message"))
    is_staff_reply = models.BooleanField(_("Réponse de l'équipe"), default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name = _("message de support")
        verbose_name_plural = _("messages de support")

    def __str__(self):
        return f"{self.ticket.number} · {self.body[:50]}"
