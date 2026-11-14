"""Batch AI : fournisseurs de modèles, modèles, agents (configuration, outils, connaissances),
conversations, messages et consommation (tokens, coûts, journaux).

Aucune clé d'API en base : `AIProvider.api_key_env` contient seulement le NOM de la variable d'environnement.
"""
import os
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class AIProvider(models.Model):
    class Kind(models.TextChoices):
        ANTHROPIC = "anthropic", "Anthropic (Claude)"
        OPENAI = "openai", "OpenAI"
        OPENAI_COMPATIBLE = "openai_compatible", _("Compatible OpenAI (autre fournisseur)")
        FAKE = "fake", _("Factice (tests et développement)")

    name = models.CharField(_("Nom"), max_length=80)
    slug = models.SlugField(max_length=40, unique=True)
    kind = models.CharField(_("Type"), max_length=20, choices=Kind.choices)
    base_url = models.URLField(_("Adresse de l'API"), blank=True, help_text=_("Seulement pour un fournisseur compatible OpenAI."))
    api_key_env = models.CharField(_("Variable d'environnement de la clé"), max_length=60, blank=True,
                                   help_text=_("Le NOM de la variable (ex. ANTHROPIC_API_KEY), jamais la clé elle-même."))
    is_active = models.BooleanField(_("Actif"), default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("fournisseur IA")
        verbose_name_plural = _("fournisseurs IA")

    def api_key(self):
        if not self.api_key_env:
            return ""
        return getattr(settings, self.api_key_env, "") or os.environ.get(self.api_key_env, "")

    @property
    def is_configured(self):
        return self.kind == self.Kind.FAKE or bool(self.api_key())

    def __str__(self):
        return self.name


class AIModel(models.Model):
    provider = models.ForeignKey(AIProvider, on_delete=models.PROTECT, related_name="models", verbose_name=_("Fournisseur"))
    name = models.CharField(_("Nom"), max_length=80)
    model_id = models.CharField(_("Identifiant du modèle"), max_length=80)
    input_cost_per_mtok = models.DecimalField(_("Coût entrée ($ / million de tokens)"), max_digits=8, decimal_places=4, default=Decimal("0"))
    output_cost_per_mtok = models.DecimalField(_("Coût sortie ($ / million de tokens)"), max_digits=8, decimal_places=4, default=Decimal("0"))
    context_window = models.PositiveIntegerField(_("Fenêtre de contexte (tokens)"), default=200_000)
    max_output_tokens = models.PositiveIntegerField(_("Sortie maximale (tokens)"), default=16_000)
    is_active = models.BooleanField(_("Actif"), default=True)

    class Meta:
        ordering = ["provider__name", "name"]
        verbose_name = _("modèle IA")
        verbose_name_plural = _("modèles IA")
        constraints = [models.UniqueConstraint(fields=["provider", "model_id"], name="unique_model_per_provider")]

    def cost(self, input_tokens, output_tokens):
        return ((Decimal(input_tokens) * self.input_cost_per_mtok + Decimal(output_tokens) * self.output_cost_per_mtok)
                / Decimal(1_000_000)).quantize(Decimal("0.000001"))

    def __str__(self):
        return f"{self.name} ({self.provider.name})"


class AgentTool(models.Model):
    """Outil qu'un agent peut appeler. `handler` = clé du registre agents/tools.py (le code reste côté serveur)."""

    name = models.CharField(_("Nom"), max_length=80)
    slug = models.SlugField(max_length=60, unique=True)
    description = models.CharField(_("Description pour le modèle"), max_length=500)
    handler = models.CharField(_("Fonction"), max_length=60, help_text=_("Clé du registre d'outils (agents/tools.py)."))
    input_schema = models.JSONField(_("Schéma des paramètres (JSON Schema)"), default=dict, blank=True)
    is_active = models.BooleanField(_("Actif"), default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("outil d'agent")
        verbose_name_plural = _("outils d'agents")

    def __str__(self):
        return self.name


class AIAgent(models.Model):
    class Category(models.TextChoices):
        AGENT = "agents", _("Agent IA")
        COPILOT = "copilots", _("Copilote IA")
        ASSISTANT = "assistants", _("Assistant")
        SOLUTION = "solutions", _("Solution IA")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        BETA = "beta", _("Bêta")
        LIVE = "live", _("Disponible")
        ARCHIVED = "archived", _("Archivé")

    class Access(models.TextChoices):
        PUBLIC = "public", _("Tout compte connecté")
        SUBSCRIBERS = "subscribers", _("Abonnés seulement")
        STAFF = "staff", _("Équipe seulement")

    name = models.CharField(_("Nom"), max_length=100)
    slug = models.SlugField(max_length=110, unique=True, blank=True)
    category = models.CharField(_("Catégorie"), max_length=12, choices=Category.choices, default=Category.AGENT, db_index=True)
    tagline = models.CharField(_("Accroche"), max_length=180, blank=True)
    description = models.TextField(_("Description"), blank=True)
    icon = models.CharField(_("Icône"), max_length=8, default="◆")
    system_prompt = models.TextField(_("Instructions (prompt système)"))
    model = models.ForeignKey(AIModel, on_delete=models.PROTECT, related_name="agents", verbose_name=_("Modèle"))
    tools = models.ManyToManyField(AgentTool, blank=True, related_name="agents", verbose_name=_("Outils"))
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    access = models.CharField(_("Accès"), max_length=12, choices=Access.choices, default=Access.PUBLIC)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.SET_NULL, related_name="agents",
                                verbose_name=_("Produit (abonnement)"),
                                help_text=_("Les abonnés d'un plan de ce produit ont accès à l'agent sans limite quotidienne."))
    messages_per_day = models.PositiveIntegerField(_("Messages gratuits par jour"), null=True, blank=True,
                                                   help_text=_("Vide = valeur par défaut (AI_FREE_MESSAGES_PER_DAY)."))
    starter_prompts = models.JSONField(_("Exemples de questions"), default=list, blank=True)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "name"]
        verbose_name = _("agent IA")
        verbose_name_plural = _("agents IA")

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:100] or "agent"
            slug, n = base, 2
            while AIAgent.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("agents:detail", args=[self.slug])

    @property
    def is_public(self):
        return self.status in (self.Status.BETA, self.Status.LIVE)

    def __str__(self):
        return self.name


class AgentConfiguration(models.Model):
    class Effort(models.TextChoices):
        LOW = "low", _("Faible (rapide, économique)")
        MEDIUM = "medium", _("Moyen")
        HIGH = "high", _("Élevé (raisonnement poussé)")

    agent = models.OneToOneField(AIAgent, on_delete=models.CASCADE, related_name="configuration")
    max_tokens = models.PositiveIntegerField(_("Longueur maximale de réponse (tokens)"), default=8000)
    effort = models.CharField(_("Effort de réflexion"), max_length=8, choices=Effort.choices, default=Effort.MEDIUM,
                              help_text=_("Utilisé par les modèles Claude récents."))
    temperature = models.DecimalField(_("Température"), max_digits=3, decimal_places=2, null=True, blank=True,
                                      help_text=_("Seulement pour les fournisseurs compatibles OpenAI ; ignorée par Claude."))
    history_messages = models.PositiveSmallIntegerField(_("Messages d'historique envoyés"), default=20)
    max_tool_rounds = models.PositiveSmallIntegerField(_("Appels d'outils maximum par réponse"), default=5)
    extra = models.JSONField(_("Réglages avancés"), default=dict, blank=True)

    class Meta:
        verbose_name = _("configuration")
        verbose_name_plural = _("configurations")

    def __str__(self):
        return f"Configuration de {self.agent}"


class AgentKnowledge(models.Model):
    """Connaissance fournie à l'agent (texte ajouté au contexte, présenté comme une donnée)."""

    agent = models.ForeignKey(AIAgent, on_delete=models.CASCADE, related_name="knowledge")
    title = models.CharField(_("Titre"), max_length=150)
    content = models.TextField(_("Contenu"))
    position = models.PositiveSmallIntegerField(_("Position"), default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = _("connaissance")
        verbose_name_plural = _("connaissances")

    def __str__(self):
        return self.title


class AIConversation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ai_conversations")
    agent = models.ForeignKey(AIAgent, on_delete=models.CASCADE, related_name="conversations")
    title = models.CharField(_("Titre"), max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = _("conversation IA")
        verbose_name_plural = _("conversations IA")
        indexes = [models.Index(fields=["user", "-updated_at"])]

    def get_absolute_url(self):
        return reverse("agents:conversation", args=[self.agent.slug, self.pk])

    def __str__(self):
        return self.title or f"Conversation {self.pk}"


class AIMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", _("Utilisateur")
        ASSISTANT = "assistant", _("Agent")
        ERROR = "error", _("Erreur")

    class Status(models.TextChoices):
        PENDING = "pending", _("En cours")
        DONE = "done", _("Terminé")
        ERROR = "error", _("Erreur")

    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField(blank=True)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.DONE)
    tool_calls = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name = _("message IA")
        verbose_name_plural = _("messages IA")

    def __str__(self):
        return f"{self.role}: {self.content[:60]}"


class AIUsage(models.Model):
    """Consommation et journal d'un appel au modèle : tokens, coût, durée, succès ou erreur."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="ai_usage")
    agent = models.ForeignKey(AIAgent, null=True, on_delete=models.SET_NULL, related_name="usage")
    model = models.ForeignKey(AIModel, null=True, on_delete=models.SET_NULL, related_name="usage")
    message = models.ForeignKey(AIMessage, null=True, blank=True, on_delete=models.SET_NULL, related_name="usage")
    input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    cost = models.DecimalField(_("Coût ($)"), max_digits=10, decimal_places=6, default=Decimal("0"))
    latency_ms = models.PositiveIntegerField(default=0)
    success = models.BooleanField(default=True)
    error = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("consommation IA")
        verbose_name_plural = _("consommation IA")
        indexes = [models.Index(fields=["user", "created_at"]), models.Index(fields=["agent", "created_at"])]

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.agent} {self.input_tokens}+{self.output_tokens}"
