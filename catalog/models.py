"""Batch Software : catalogue de produits logiciels (SaaS, applications web, API, outils pour développeurs…).

Un produit peut aussi représenter un agent IA ou une automatisation vendus comme produits (champ `division`).
Les plans d'abonnement d'un produit sont dans billing.SubscriptionPlan (product=…).
"""
from decimal import Decimal

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from core.divisions import Division
from core.validators import ImageUploadValidator


class ProductCategory(models.Model):
    name = models.CharField(_("Nom"), max_length=80)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, default=Division.SOFTWARE)
    description = models.CharField(_("Description"), max_length=255, blank=True)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)

    class Meta:
        ordering = ["position", "name"]
        verbose_name = _("catégorie de produits")
        verbose_name_plural = _("catégories de produits")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:90]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    def public(self):
        return self.exclude(status=Product.Status.DRAFT)

    def with_relations(self):
        return self.select_related("category").prefetch_related("features")


class Product(models.Model):
    class Type(models.TextChoices):
        SAAS = "saas", "SaaS"
        WEB_APP = "web_app", _("Application web")
        API = "api", "API"
        DEV_TOOL = "dev_tool", _("Outil pour développeurs")
        BUSINESS_TOOL = "business_tool", _("Outil pour entreprises")
        AI_AGENT = "ai_agent", _("Agent IA")
        AUTOMATION = "automation", _("Automatisation")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        BETA = "beta", _("Bêta")
        LIVE = "live", _("Disponible")
        DEPRECATED = "deprecated", _("Abandonné")

    name = models.CharField(_("Nom"), max_length=120)
    slug = models.SlugField(max_length=130, unique=True, blank=True)
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, default=Division.SOFTWARE, db_index=True)
    product_type = models.CharField(_("Type"), max_length=16, choices=Type.choices, default=Type.SAAS)
    category = models.ForeignKey(ProductCategory, null=True, blank=True, on_delete=models.SET_NULL, related_name="products",
                                 verbose_name=_("Catégorie"))
    tagline = models.CharField(_("Accroche"), max_length=180, blank=True)
    description = models.TextField(_("Description"), blank=True)
    logo = models.ImageField(_("Logo"), upload_to="products/logos/", blank=True, validators=[ImageUploadValidator(2)])
    status = models.CharField(_("Statut"), max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True)
    website_url = models.URLField(_("Lien du produit"), blank=True)
    docs_url = models.URLField(_("Documentation externe"), blank=True,
                               help_text=_("Facultatif : la documentation interne (/docs/) est reliée automatiquement."))
    price_from = models.DecimalField(_("Prix à partir de"), max_digits=10, decimal_places=2, null=True, blank=True)
    pricing_note = models.CharField(_("Précision sur le prix"), max_length=120, blank=True,
                                    help_text=_("Ex. « par mois », « sur devis », « gratuit en bêta »."))
    current_version = models.CharField(_("Version actuelle"), max_length=30, blank=True)
    is_featured = models.BooleanField(_("Mis en avant"), default=False)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)
    seo_title = models.CharField(_("Titre SEO"), max_length=70, blank=True)
    seo_description = models.CharField(_("Description SEO"), max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["position", "name"]
        verbose_name = _("produit")
        verbose_name_plural = _("produits")
        indexes = [models.Index(fields=["division", "status"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:120] or "produit"
            slug, n = base, 2
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.slug])

    @property
    def is_available(self):
        return self.status in (self.Status.BETA, self.Status.LIVE)

    @property
    def is_free(self):
        return self.price_from is not None and self.price_from == Decimal("0")

    def __str__(self):
        return self.name


class ProductFeature(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="features")
    title = models.CharField(_("Fonctionnalité"), max_length=120)
    description = models.CharField(_("Description"), max_length=300, blank=True)
    icon = models.CharField(_("Icône"), max_length=8, blank=True, help_text=_("Un caractère ou un émoji."))
    position = models.PositiveSmallIntegerField(_("Position"), default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = _("fonctionnalité")
        verbose_name_plural = _("fonctionnalités")

    def __str__(self):
        return self.title


class ProductVersion(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="versions")
    version = models.CharField(_("Version"), max_length=30)
    notes = models.TextField(_("Nouveautés"), blank=True)
    released_at = models.DateField(_("Date de sortie"))

    class Meta:
        ordering = ["-released_at", "-id"]
        verbose_name = _("version")
        verbose_name_plural = _("versions")
        constraints = [models.UniqueConstraint(fields=["product", "version"], name="unique_product_version")]

    def __str__(self):
        return f"{self.product} {self.version}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(_("Image"), upload_to="products/images/", validators=[ImageUploadValidator(5)])
    alt = models.CharField(_("Texte alternatif"), max_length=150)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = _("image")
        verbose_name_plural = _("images")

    def __str__(self):
        return self.alt
