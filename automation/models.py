"""Batch Automation : workflows (déclencheur → étapes → conditions → actions), intégrations, exécutions et journaux.

Secrets des intégrations : soit le NOM d'une variable d'environnement (intégrations de la plateforme),
soit une valeur chiffrée (Fernet, clé dérivée de SECRET_KEY) pour les intégrations des clients. Jamais en clair.
"""
import base64
import hashlib
import os
import secrets

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


def _fernet():
    from cryptography.fernet import Fernet

    key = base64.urlsafe_b64encode(hashlib.sha256(("automation:" + settings.SECRET_KEY).encode()).digest())
    return Fernet(key)


def _token():
    return secrets.token_urlsafe(32)


class Integration(models.Model):
    class Kind(models.TextChoices):
        EMAIL = "email", _("Courriel")
        WEBHOOK = "webhook", _("Webhook sortant")
        HTTP = "http", _("API externe (HTTP)")
        SLACK = "slack", "Slack"
        DISCORD = "discord", "Discord"
        GOOGLE = "google", "Google"
        MICROSOFT = "microsoft", "Microsoft"
        CRM = "crm", _("CRM")

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="integrations")
    name = models.CharField(_("Nom"), max_length=100)
    kind = models.CharField(_("Type"), max_length=12, choices=Kind.choices)
    config = models.JSONField(_("Réglages"), default=dict, blank=True,
                              help_text=_("Ex. {\"url\": \"https://…\"} ou {\"to\": \"equipe@exemple.com\"}. Aucun secret ici."))
    secret_env = models.CharField(_("Variable d'environnement du secret"), max_length=60, blank=True,
                                  help_text=_("Intégrations de la plateforme : le NOM de la variable (ex. SLACK_WEBHOOK_URL)."))
    encrypted_secret = models.TextField(blank=True, editable=False)
    is_active = models.BooleanField(_("Active"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("intégration")
        verbose_name_plural = _("intégrations")

    def set_secret(self, value):
        self.encrypted_secret = _fernet().encrypt(value.encode()).decode() if value else ""

    def get_secret(self):
        if self.secret_env:
            return getattr(settings, self.secret_env, "") or os.environ.get(self.secret_env, "")
        if self.encrypted_secret:
            return _fernet().decrypt(self.encrypted_secret.encode()).decode()
        return ""

    @property
    def has_secret(self):
        return bool(self.secret_env or self.encrypted_secret)

    def __str__(self):
        return f"{self.name} ({self.get_kind_display()})"


class Workflow(models.Model):
    class Trigger(models.TextChoices):
        MANUAL = "manual", _("Manuel")
        SCHEDULE = "schedule", _("Planifié")
        WEBHOOK = "webhook", _("Webhook entrant")
        EVENT = "event", _("Événement de la plateforme")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        ACTIVE = "active", _("Actif")
        PAUSED = "paused", _("En pause")

    EVENTS = [
        ("billing.order.paid", _("Commande payée")),
        ("billing.subscription.active", _("Nouvel abonnement")),
        ("solutions.quote.created", _("Nouvelle demande de devis")),
        ("support.ticket.created", _("Nouveau ticket de support")),
        ("accounts.user.signup", _("Nouvelle inscription")),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workflows")
    name = models.CharField(_("Nom"), max_length=120)
    slug = models.SlugField(max_length=130, blank=True)
    description = models.TextField(_("Description"), blank=True)
    trigger_type = models.CharField(_("Déclencheur"), max_length=10, choices=Trigger.choices, default=Trigger.MANUAL)
    schedule_minutes = models.PositiveIntegerField(_("Toutes les N minutes"), null=True, blank=True)
    next_run_at = models.DateTimeField(_("Prochaine exécution"), null=True, blank=True, db_index=True)
    event_name = models.CharField(_("Événement"), max_length=60, blank=True, choices=EVENTS)
    webhook_token = models.CharField(max_length=64, unique=True, default=_token, editable=False)
    webhook_secret = models.CharField(max_length=64, default=_token, editable=False)
    require_signature = models.BooleanField(_("Signature HMAC obligatoire"), default=False)
    status = models.CharField(_("Statut"), max_length=8, choices=Status.choices, default=Status.DRAFT, db_index=True)
    max_retries = models.PositiveSmallIntegerField(_("Nouvelles tentatives"), default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("workflow")
        verbose_name_plural = _("workflows")
        indexes = [models.Index(fields=["trigger_type", "status"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:120] or "workflow"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("automation:workflow", args=[self.pk])

    def webhook_url(self):
        return f"{settings.SITE_URL}{reverse('automation:hook', args=[self.webhook_token])}"

    def __str__(self):
        return self.name


class WorkflowStep(models.Model):
    class Kind(models.TextChoices):
        ACTION = "action", _("Action")
        CONDITION = "condition", _("Condition")

    class Operator(models.TextChoices):
        EQUALS = "equals", _("est égal à")
        NOT_EQUALS = "not_equals", _("est différent de")
        CONTAINS = "contains", _("contient")
        GT = "gt", _("est plus grand que")
        LT = "lt", _("est plus petit que")
        EXISTS = "exists", _("existe")
        NOT_EXISTS = "not_exists", _("n'existe pas")

    class OnFalse(models.TextChoices):
        STOP = "stop", _("Arrêter le workflow")
        SKIP_NEXT = "skip_next", _("Sauter l'étape suivante")

    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name="steps")
    position = models.PositiveSmallIntegerField(_("Ordre"), default=0)
    name = models.CharField(_("Nom"), max_length=100, blank=True)
    kind = models.CharField(_("Type"), max_length=10, choices=Kind.choices, default=Kind.ACTION)
    action = models.CharField(_("Action"), max_length=30, blank=True, help_text=_("Voir la liste des actions (automation/engine.py)."))
    integration = models.ForeignKey(Integration, null=True, blank=True, on_delete=models.SET_NULL, related_name="steps")
    config = models.JSONField(_("Paramètres"), default=dict, blank=True,
                              help_text=_("Les valeurs peuvent utiliser {{ payload.champ }} ou {{ steps.1.resultat }}."))
    condition_field = models.CharField(_("Champ testé"), max_length=120, blank=True, help_text=_("Ex. payload.total"))
    condition_operator = models.CharField(_("Opérateur"), max_length=10, choices=Operator.choices, blank=True)
    condition_value = models.CharField(_("Valeur"), max_length=200, blank=True)
    on_false = models.CharField(_("Si la condition est fausse"), max_length=10, choices=OnFalse.choices, default=OnFalse.STOP)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = _("étape")
        verbose_name_plural = _("étapes")

    def __str__(self):
        return self.name or f"{self.get_kind_display()} {self.position}"


class AutomationExecution(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("En attente")
        RUNNING = "running", _("En cours")
        SUCCEEDED = "succeeded", _("Réussie")
        FAILED = "failed", _("Échouée")
        RETRYING = "retrying", _("Nouvelle tentative prévue")
        STOPPED = "stopped", _("Arrêtée par une condition")

    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name="executions")
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    trigger = models.CharField(_("Déclenchée par"), max_length=20)
    payload = models.JSONField(default=dict, blank=True)
    context = models.JSONField(default=dict, blank=True)
    attempts = models.PositiveSmallIntegerField(_("Tentatives"), default=0)
    error = models.TextField(_("Erreur"), blank=True)
    next_retry_at = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("exécution")
        verbose_name_plural = _("exécutions")
        indexes = [models.Index(fields=["workflow", "-created_at"])]

    def __str__(self):
        return f"{self.workflow} · {self.get_status_display()} ({self.created_at:%Y-%m-%d %H:%M})"


class ExecutionLog(models.Model):
    class Level(models.TextChoices):
        INFO = "info", "Info"
        WARNING = "warning", _("Avertissement")
        ERROR = "error", _("Erreur")

    execution = models.ForeignKey(AutomationExecution, on_delete=models.CASCADE, related_name="logs")
    step = models.ForeignKey(WorkflowStep, null=True, blank=True, on_delete=models.SET_NULL, related_name="logs")
    level = models.CharField(max_length=8, choices=Level.choices, default=Level.INFO)
    message = models.CharField(max_length=500)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name = _("journal d'exécution")
        verbose_name_plural = _("journaux d'exécution")

    def __str__(self):
        return f"[{self.level}] {self.message}"
