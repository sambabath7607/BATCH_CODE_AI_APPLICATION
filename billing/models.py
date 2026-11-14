"""Commerce de la plateforme : plans et abonnements, commandes génériques, paiements, factures.

- Les formations gardent leur propre commande (marketplace.Order : professeur choisi, commission).
- `Payment` est le registre de TOUS les paiements reçus par Stripe (formations, abonnements, services…),
  rempli depuis le webhook : c'est la source du tableau des revenus (objectif 10 000 $/mois).
- Aucune donnée de carte n'est stockée : Stripe Checkout encaisse, on garde seulement les identifiants Stripe.
"""
from decimal import Decimal

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from core.divisions import Division

ZERO = Decimal("0.00")


class SubscriptionPlan(models.Model):
    class Interval(models.TextChoices):
        MONTH = "month", _("Mensuel")
        YEAR = "year", _("Annuel")

    name = models.CharField(_("Nom"), max_length=100)
    slug = models.SlugField(max_length=110, unique=True, blank=True)
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="plans",
                                verbose_name=_("Produit"), help_text=_("Vide pour un plan de plateforme (ex. Academy tout inclus)."))
    description = models.CharField(_("Description"), max_length=255, blank=True)
    price = models.DecimalField(_("Prix"), max_digits=10, decimal_places=2)
    currency = models.CharField(_("Devise"), max_length=3, default="cad")
    interval = models.CharField(_("Période"), max_length=5, choices=Interval.choices, default=Interval.MONTH)
    trial_days = models.PositiveSmallIntegerField(_("Jours d'essai"), default=0)
    features = models.JSONField(_("Avantages"), default=list, blank=True, help_text=_("Liste de textes, un par avantage."))
    ai_messages_per_month = models.PositiveIntegerField(_("Messages IA par mois"), null=True, blank=True,
                                                        help_text=_("Vide = illimité (dans la limite du raisonnable)."))
    automation_runs_per_month = models.PositiveIntegerField(_("Exécutions d'automatisation par mois"), null=True, blank=True)
    grants_academy = models.BooleanField(_("Donne accès à toute l'Academy"), default=False)
    is_active = models.BooleanField(_("Actif"), default=True)
    is_featured = models.BooleanField(_("Mis en avant"), default=False)
    position = models.PositiveSmallIntegerField(_("Position"), default=0)
    stripe_price_id = models.CharField(_("Prix Stripe (facultatif)"), max_length=64, blank=True,
                                       help_text=_("Identifiant price_… créé dans Stripe. Vide : le prix ci-dessus est envoyé à Stripe."))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["division", "position", "price"]
        verbose_name = _("plan d'abonnement")
        verbose_name_plural = _("plans d'abonnement")

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(f"{self.product.name if self.product_id else self.division}-{self.name}")[:100] or "plan"
            slug, n = base, 2
            while SubscriptionPlan.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.price} $/{self.get_interval_display().lower()})"


class SubscriptionQuerySet(models.QuerySet):
    ACTIVE = ("active", "trialing")

    def active(self):
        return self.filter(status__in=self.ACTIVE)


class Subscription(models.Model):
    class Status(models.TextChoices):
        INCOMPLETE = "incomplete", _("Incomplet")
        TRIALING = "trialing", _("Essai")
        ACTIVE = "active", _("Actif")
        PAST_DUE = "past_due", _("Paiement en retard")
        UNPAID = "unpaid", _("Impayé")
        CANCELED = "canceled", _("Annulé")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name="subscriptions", verbose_name=_("Plan"))
    status = models.CharField(_("Statut"), max_length=12, choices=Status.choices, default=Status.INCOMPLETE, db_index=True)
    stripe_subscription_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    stripe_customer_id = models.CharField(max_length=64, blank=True)
    current_period_end = models.DateTimeField(_("Fin de la période"), null=True, blank=True)
    cancel_at_period_end = models.BooleanField(_("Annulation en fin de période"), default=False)
    started_at = models.DateTimeField(_("Début"), default=timezone.now)
    canceled_at = models.DateTimeField(_("Annulé le"), null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = SubscriptionQuerySet.as_manager()

    class Meta:
        ordering = ["-started_at"]
        verbose_name = _("abonnement")
        verbose_name_plural = _("abonnements")
        indexes = [models.Index(fields=["user", "status"])]

    @property
    def is_active(self):
        return self.status in SubscriptionQuerySet.ACTIVE

    def __str__(self):
        return f"{self.user} · {self.plan.name} ({self.get_status_display()})"


class Order(models.Model):
    """Commande générique (logiciel, forfait de service, acompte…). Les formations utilisent marketplace.Order."""

    class Status(models.TextChoices):
        PENDING = "pending", _("En attente")
        PAID = "paid", _("Payée")
        FAILED = "failed", _("Échouée")
        REFUNDED = "refunded", _("Remboursée")
        CANCELED = "canceled", _("Annulée")

    class Kind(models.TextChoices):
        ONE_TIME = "one_time", _("Paiement unique")
        DEPOSIT = "deposit", _("Acompte")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="billing_orders")
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    kind = models.CharField(_("Type"), max_length=10, choices=Kind.choices, default=Kind.ONE_TIME)
    subtotal = models.DecimalField(_("Sous-total"), max_digits=10, decimal_places=2, default=ZERO)
    tax_amount = models.DecimalField(_("Taxes"), max_digits=10, decimal_places=2, default=ZERO)
    tax_detail = models.JSONField(default=list, blank=True)
    total = models.DecimalField(_("Total"), max_digits=10, decimal_places=2, default=ZERO)
    currency = models.CharField(max_length=3, default="cad")
    stripe_session_id = models.CharField(max_length=255, blank=True, db_index=True)
    stripe_payment_intent = models.CharField(max_length=255, blank=True)
    note = models.CharField(_("Note"), max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("commande")
        verbose_name_plural = _("commandes")

    @property
    def number(self):
        return f"BCI-{self.pk:06d}"

    def __str__(self):
        return f"{self.number} ({self.get_status_display()})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    content_type = models.ForeignKey(ContentType, null=True, blank=True, on_delete=models.PROTECT)
    object_id = models.PositiveBigIntegerField(null=True, blank=True)
    item = GenericForeignKey("content_type", "object_id")
    description = models.CharField(_("Description"), max_length=255)
    unit_price = models.DecimalField(_("Prix unitaire"), max_digits=10, decimal_places=2)
    quantity = models.PositiveSmallIntegerField(_("Quantité"), default=1)
    amount = models.DecimalField(_("Montant"), max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = _("ligne de commande")
        verbose_name_plural = _("lignes de commande")
        indexes = [models.Index(fields=["content_type", "object_id"])]

    def __str__(self):
        return self.description


class Payment(models.Model):
    """Un paiement (ou un remboursement) reçu par Stripe. `provider_reference` unique = pas de doublon si Stripe renvoie l'événement."""

    class Kind(models.TextChoices):
        ONE_TIME = "one_time", _("Paiement unique")
        SUBSCRIPTION = "subscription", _("Abonnement")
        RENEWAL = "renewal", _("Renouvellement")
        REFUND = "refund", _("Remboursement")

    class Status(models.TextChoices):
        SUCCEEDED = "succeeded", _("Réussi")
        PARTIALLY_REFUNDED = "partially_refunded", _("Remboursé en partie")
        REFUNDED = "refunded", _("Remboursé")
        FAILED = "failed", _("Échoué")

    class Source(models.TextChoices):
        PLATFORM = "platform", _("Plateforme (logiciels, services, agents)")
        ACADEMY = "academy", _("Batch Academy (formations)")
        SESSION = "session", _("Sessions de formation")
        MEMBERSHIP = "membership", _("Abonnement « Notions de base »")
        INSTALLMENT = "installment", _("Mensualités")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="payments")
    kind = models.CharField(_("Type"), max_length=12, choices=Kind.choices)
    status = models.CharField(_("Statut"), max_length=20, choices=Status.choices, default=Status.SUCCEEDED, db_index=True)
    source = models.CharField(_("Origine"), max_length=12, choices=Source.choices, default=Source.PLATFORM, db_index=True)
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, blank=True, db_index=True)
    amount = models.DecimalField(_("Montant"), max_digits=10, decimal_places=2)
    refunded_amount = models.DecimalField(_("Remboursé"), max_digits=10, decimal_places=2, default=ZERO)
    currency = models.CharField(max_length=3, default="cad")
    description = models.CharField(_("Description"), max_length=255, blank=True)
    order = models.ForeignKey(Order, null=True, blank=True, on_delete=models.SET_NULL, related_name="payments")
    academy_order = models.ForeignKey("marketplace.Order", null=True, blank=True, on_delete=models.SET_NULL, related_name="ledger_payments")
    subscription = models.ForeignKey(Subscription, null=True, blank=True, on_delete=models.SET_NULL, related_name="payments")
    provider = models.CharField(max_length=20, default="stripe")
    provider_reference = models.CharField(_("Référence Stripe"), max_length=255, unique=True)
    payment_intent = models.CharField(max_length=255, blank=True, db_index=True)
    created_at = models.DateTimeField(_("Date"), default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("paiement")
        verbose_name_plural = _("paiements")

    @property
    def net_amount(self):
        return self.amount - self.refunded_amount

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d} {self.amount} {self.currency.upper()} · {self.description}"


class Invoice(models.Model):
    number = models.CharField(_("Numéro"), max_length=24, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="invoices")
    payment = models.OneToOneField(Payment, on_delete=models.PROTECT, related_name="invoice")
    subtotal = models.DecimalField(_("Sous-total"), max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(_("Taxes"), max_digits=10, decimal_places=2, default=ZERO)
    total = models.DecimalField(_("Total"), max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="cad")
    billing_name = models.CharField(_("Nom"), max_length=200, blank=True)
    billing_email = models.EmailField(_("Courriel"), blank=True)
    pdf = models.FileField(_("PDF"), upload_to="invoices/%Y/", blank=True)
    issued_at = models.DateTimeField(_("Émise le"), default=timezone.now)

    class Meta:
        ordering = ["-issued_at"]
        verbose_name = _("facture")
        verbose_name_plural = _("factures")

    def __str__(self):
        return self.number


class YoutubeBridge(models.Model):
    """Dernier état de l'offre YouTube Uploader envoyé au service (api.batchcodeia.com) par le pont signé."""

    class Offer(models.TextChoices):
        FREE = "gratuit", _("Gratuit")
        PRO = "pro", _("Pro")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="youtube_bridge")
    offer = models.CharField(_("Offre"), max_length=10, choices=Offer.choices, default=Offer.FREE)
    email = models.EmailField(_("Courriel envoyé"), blank=True)
    period_end = models.DateTimeField(_("Fin de la période"), null=True, blank=True)
    delivered = models.BooleanField(_("Reçu par le service"), default=False)
    account_created = models.BooleanField(_("Compte créé sur le service"), default=False)
    attempts = models.PositiveSmallIntegerField(_("Tentatives"), default=0)
    last_error = models.CharField(_("Dernière erreur"), max_length=255, blank=True)
    sent_at = models.DateTimeField(_("Dernier envoi"), null=True, blank=True)
    delivered_at = models.DateTimeField(_("Reçu le"), null=True, blank=True)

    class Meta:
        verbose_name = _("pont YouTube Uploader")
        verbose_name_plural = _("ponts YouTube Uploader")

    def __str__(self):
        return f"{self.user} · {self.get_offer_display()}"
