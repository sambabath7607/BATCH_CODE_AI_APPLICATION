"""Forfaits de services (sites, applications, agents IA, automatisations) et demandes de devis.

C'est la source de revenus la plus rapide : un forfait se réserve en payant un acompte en ligne
(billing.Order de type « acompte ») ; un projet sur mesure passe par une demande de devis.
"""
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from core.divisions import Division


class ServicePackage(models.Model):
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, db_index=True)
    name = models.CharField(_("Nom"), max_length=120)
    slug = models.SlugField(max_length=130, unique=True, blank=True)
    summary = models.CharField(_("Résumé"), max_length=255)
    description = models.TextField(_("Description"), blank=True)
    deliverables = models.JSONField(_("Livrables"), default=list, blank=True, help_text=_("Liste de textes, un par livrable."))
    price = models.DecimalField(_("Prix"), max_digits=10, decimal_places=2)
    price_is_starting = models.BooleanField(_("Prix « à partir de »"), default=True)
    deposit_percent = models.PositiveSmallIntegerField(_("Acompte (%)"), default=30,
                                                       help_text=_("Part payée en ligne pour réserver. 0 = devis seulement."))
    delivery_days = models.PositiveSmallIntegerField(_("Délai (jours ouvrables)"), default=10)
    is_featured = models.BooleanField(_("Mis en avant"), default=False)
    is_active = models.BooleanField(_("Actif"), default=True)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["division", "position", "price"]
        verbose_name = _("forfait de service")
        verbose_name_plural = _("forfaits de services")

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:120] or "forfait"
            slug, n = base, 2
            while ServicePackage.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def deposit_amount(self):
        return (self.price * Decimal(self.deposit_percent) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def can_book_online(self):
        return self.is_active and self.deposit_percent > 0 and self.deposit_amount > 0

    def get_absolute_url(self):
        return reverse("solutions:package", args=[self.slug])

    def __str__(self):
        return self.name


class QuoteRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "new", _("Nouvelle")
        CONTACTED = "contacted", _("Contactée")
        PROPOSAL = "proposal", _("Proposition envoyée")
        WON = "won", _("Gagnée")
        LOST = "lost", _("Perdue")

    class Budget(models.TextChoices):
        UNKNOWN = "", _("Je ne sais pas encore")
        SMALL = "lt2k", _("Moins de 2 000 $")
        MEDIUM = "2k-5k", _("2 000 à 5 000 $")
        LARGE = "5k-15k", _("5 000 à 15 000 $")
        XL = "gt15k", _("Plus de 15 000 $")

    package = models.ForeignKey(ServicePackage, null=True, blank=True, on_delete=models.SET_NULL, related_name="quotes",
                                verbose_name=_("Forfait"))
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="quote_requests")
    name = models.CharField(_("Nom"), max_length=120)
    email = models.EmailField(_("Courriel"))
    company = models.CharField(_("Entreprise"), max_length=150, blank=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True)
    budget = models.CharField(_("Budget"), max_length=8, choices=Budget.choices, blank=True)
    message = models.TextField(_("Votre besoin"))
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.NEW, db_index=True)
    estimated_value = models.DecimalField(_("Valeur estimée"), max_digits=10, decimal_places=2, null=True, blank=True)
    internal_note = models.TextField(_("Note interne"), blank=True)
    created_at = models.DateTimeField(_("Reçue le"), auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("demande de devis")
        verbose_name_plural = _("demandes de devis")

    def __str__(self):
        return f"{self.name} · {self.get_division_display() or '—'} ({self.get_status_display()})"
