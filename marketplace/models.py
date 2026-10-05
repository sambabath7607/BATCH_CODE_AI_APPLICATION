from django.utils.translation import gettext, gettext_lazy
from decimal import Decimal

from django.conf import settings
from django.db import models


class Order(models.Model):
    class Kind(models.TextChoices):
        PURCHASE = "purchase", "Achat"
        GIFT = "gift", "Cadeau"
        LICENSE = "license", gettext_lazy("Licence d'équipe")

    class Status(models.TextChoices):
        PENDING = "pending", gettext_lazy("En attente")
        PAID = "paid", gettext_lazy("Payée")
        FAILED = "failed", gettext_lazy("Échouée")
        REFUNDED = "refunded", gettext_lazy("Remboursée")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PURCHASE)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    subtotal = models.DecimalField("Sous-total", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    discount = models.DecimalField("Rabais", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField("Taxes", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    tax_detail = models.JSONField(gettext_lazy("Détail des taxes"), default=dict, blank=True)
    coupon = models.ForeignKey("Coupon", null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    path = models.ForeignKey("learning.LearningPath", null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=3, default="cad")
    stripe_session_id = models.CharField(max_length=255, blank=True, db_index=True)
    stripe_payment_intent = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def number(self):
        return f"BC-{self.pk:06d}"

    def __str__(self):
        return f"{self.number} ({self.get_status_display()})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    course = models.ForeignKey("courses.Course", on_delete=models.PROTECT, related_name="order_items")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="chosen_in_items",
        verbose_name="Professeur choisi",
    )
    list_price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    price = models.DecimalField(max_digits=8, decimal_places=2)
    platform_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    instructor_earning = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["order", "course"], name="one_line_per_course_per_order"),
        ]

    def __str__(self):
        return f"{self.order.number} · {self.course.title}"


class Coupon(models.Model):
    code = models.CharField(max_length=30, unique=True, help_text=gettext_lazy("Sera converti en majuscules."))
    percent_off = models.PositiveSmallIntegerField("Rabais (%)", null=True, blank=True)
    amount_off = models.DecimalField("Rabais ($)", max_digits=8, decimal_places=2, null=True, blank=True)
    course = models.ForeignKey(
        "courses.Course", null=True, blank=True, on_delete=models.CASCADE, related_name="coupons",
        help_text=gettext_lazy("Vide = valable pour tous les cours."),
    )
    active = models.BooleanField(default=True)
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_to = models.DateTimeField(null=True, blank=True)
    max_uses = models.PositiveIntegerField("Utilisations maximales", null=True, blank=True)
    used_count = models.PositiveIntegerField(default=0, editable=False)

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def clean(self):
        from django.core.exceptions import ValidationError
        if bool(self.percent_off) == bool(self.amount_off):
            raise ValidationError(gettext("Indiquez soit un pourcentage, soit un montant."))
        if self.percent_off and not 1 <= self.percent_off <= 100:
            raise ValidationError(gettext("Le pourcentage doit être entre 1 et 100."))

    def problem_for(self, courses):
        """Retourne un message d'erreur, ou None si le coupon est utilisable pour ces cours."""
        from django.utils import timezone
        now = timezone.now()
        if not self.active:
            return gettext("Ce code n'est plus actif.")
        if self.valid_from and now < self.valid_from:
            return gettext("Ce code n'est pas encore valide.")
        if self.valid_to and now > self.valid_to:
            return gettext("Ce code est expiré.")
        if self.max_uses is not None and self.used_count >= self.max_uses:
            return gettext("Ce code a atteint son nombre maximal d'utilisations.")
        if self.course_id and not any(c.pk == self.course_id for c in courses):
            return gettext("Ce code ne s'applique pas à cette formation.")
        return None

    def __str__(self):
        return self.code


class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wishlist")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="wishlisted")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["user", "course"], name="one_wish_per_course")]


class RefundRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", gettext_lazy("En attente")
        APPROVED = "approved", gettext_lazy("Acceptée")
        REJECTED = "rejected", gettext_lazy("Refusée")

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="refund_requests")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="refund_requests")
    reason = models.TextField("Motif", blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    auto_decided = models.BooleanField(default=False)
    admin_note = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Remboursement {self.order.number} ({self.get_status_display()})"


class Payout(models.Model):
    """Versement fait manuellement à un professeur (virement, PayPal…) et consigné ici."""

    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="payouts")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateField()
    reference = models.CharField(gettext_lazy("Référence"), max_length=120, blank=True)
    note = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-paid_at", "-id"]

    def __str__(self):
        return f"{self.instructor} · {self.amount} $"


class OrderItemShare(models.Model):
    """Part des revenus d'une vente revenant à un professeur (figée au moment de l'achat)."""

    item = models.ForeignKey(OrderItem, on_delete=models.CASCADE, related_name="shares")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="sale_shares")
    lessons = models.PositiveIntegerField(default=0, help_text=gettext_lazy("Nombre de leçons données par ce professeur au moment de l'achat."))
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    transferred = models.DecimalField(gettext_lazy("Déjà viré (Stripe)"), max_digits=8, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        constraints = [models.UniqueConstraint(fields=["item", "teacher"], name="one_share_per_teacher_per_item")]


class ShareTransfer(models.Model):
    """Virement Stripe effectué vers un professeur pour une part de vente."""

    share = models.ForeignKey(OrderItemShare, on_delete=models.CASCADE, related_name="transfers")
    stripe_transfer_id = models.CharField(max_length=64, unique=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    reversed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class InstallmentPlan(models.Model):
    """Paiement d'une formation en plusieurs mensualités (abonnement Stripe arrêté après la dernière)."""

    class Status(models.TextChoices):
        PENDING = "pending", gettext_lazy("En attente du premier paiement")
        ACTIVE = "active", gettext_lazy("En cours")
        COMPLETED = "completed", gettext_lazy("Terminé")
        DEFAULTED = "defaulted", gettext_lazy("Interrompu (impayé)")
        CANCELLED = "cancelled", gettext_lazy("Annulé (remboursement)")

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="installment_plan")
    total_count = models.PositiveSmallIntegerField()
    paid_count = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    stripe_subscription_id = models.CharField(max_length=64, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order.number} · {self.paid_count}/{self.total_count}"


class InstallmentPayment(models.Model):
    plan = models.ForeignKey(InstallmentPlan, on_delete=models.CASCADE, related_name="payments")
    stripe_invoice_id = models.CharField(max_length=64, unique=True)
    payment_intent = models.CharField(max_length=64, blank=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)


class Membership(models.Model):
    """Abonnement mensuel « Notions de base » d'un étudiant (miroir de l'abonnement Stripe)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership")
    stripe_subscription_id = models.CharField(max_length=64, db_index=True)
    status = models.CharField(max_length=20, default="incomplete")
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_active(self):
        return self.status in ("active", "trialing")


def _new_code():
    import secrets

    return secrets.token_urlsafe(12)


class Gift(models.Model):
    """Formation offerte : le destinataire l'active avec un lien ou un code, sans payer."""

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="gift")
    course = models.ForeignKey("courses.Course", on_delete=models.PROTECT, related_name="gifts")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="gifts_to_teach",
                                verbose_name="Professeur choisi")
    recipient_name = models.CharField(max_length=100, blank=True)
    recipient_email = models.EmailField(blank=True)
    message = models.CharField(max_length=500, blank=True)
    code = models.CharField(max_length=32, unique=True, default=_new_code)
    redeemed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name="gifts_received")
    redeemed_at = models.DateTimeField(null=True, blank=True)
    enrollment = models.OneToOneField("learning.Enrollment", null=True, blank=True, on_delete=models.SET_NULL,
                                      related_name="from_gift")

    def __str__(self):
        return f"Cadeau {self.order.number} · {self.course}"


class License(models.Model):
    """Licence d'équipe : N places pour une formation, distribuées par le responsable."""

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="license")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="licenses")
    course = models.ForeignKey("courses.Course", on_delete=models.PROTECT, related_name="licenses")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="licenses_to_teach",
                                verbose_name="Professeur choisi")
    team_name = models.CharField("Équipe", max_length=120, blank=True)
    seats = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Licence {self.order.number} · {self.course} × {self.seats}"


class LicenseSeat(models.Model):
    license = models.ForeignKey(License, on_delete=models.CASCADE, related_name="seats_list")
    token = models.CharField(max_length=32, unique=True, default=_new_code)
    email = models.EmailField(blank=True)
    invited_at = models.DateTimeField(null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="license_seats")
    redeemed_at = models.DateTimeField(null=True, blank=True)
    enrollment = models.OneToOneField("learning.Enrollment", null=True, blank=True, on_delete=models.SET_NULL,
                                      related_name="from_seat")

    class Meta:
        ordering = ["id"]
