from django.contrib import admin, messages
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Invoice, Order, OrderItem, Payment, Subscription, SubscriptionPlan, YoutubeBridge


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "division", "product", "price", "interval", "grants_academy", "is_active", "is_featured", "position")
    list_filter = ("division", "interval", "is_active", "grants_academy")
    list_editable = ("price", "is_active", "is_featured", "position")
    search_fields = ("name", "product__name")
    prepopulated_fields = {"slug": ("name",)}
    list_select_related = ("product",)
    autocomplete_fields = ("product",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "status", "current_period_end", "cancel_at_period_end", "started_at")
    list_filter = ("status", "plan__division", "plan")
    search_fields = ("user__username", "user__email", "stripe_subscription_id")
    readonly_fields = ("stripe_subscription_id", "stripe_customer_id", "started_at", "canceled_at", "updated_at")
    list_select_related = ("user", "plan")
    raw_id_fields = ("user",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("content_type", "object_id", "description", "unit_price", "quantity", "amount")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("__str__", "user", "kind", "total", "status", "created_at", "paid_at")
    list_filter = ("status", "kind")
    search_fields = ("user__username", "user__email", "stripe_session_id", "note")
    readonly_fields = ("subtotal", "tax_amount", "tax_detail", "total", "stripe_session_id", "stripe_payment_intent", "created_at", "paid_at")
    inlines = [OrderItemInline]
    list_select_related = ("user",)
    raw_id_fields = ("user",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "source", "division", "kind", "amount", "refunded_amount", "status", "description")
    list_filter = ("source", "division", "kind", "status")
    search_fields = ("user__email", "user__username", "provider_reference", "payment_intent", "description")
    date_hierarchy = "created_at"
    list_select_related = ("user",)
    actions = ["refund_selected"]

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]  # le registre ne se modifie pas à la main

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Rembourser entièrement (Stripe)", permissions=["change"])
    def refund_selected(self, request, queryset):
        from .services import PaymentNotConfigured, refund_payment

        done = 0
        for payment in queryset:
            try:
                refund_payment(payment, actor=request.user, reason="Remboursement depuis l'administration")
                done += 1
            except (ValueError, PaymentNotConfigured) as exc:
                self.message_user(request, f"{payment} : {exc}", messages.WARNING)
            except Exception as exc:  # erreur Stripe : on continue avec les autres
                self.message_user(request, f"{payment} : Stripe a refusé ({exc.__class__.__name__})", messages.ERROR)
        if done:
            self.message_user(request, f"{done} paiement(s) remboursé(s).", messages.SUCCESS)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("number", "user", "total", "currency", "issued_at", "pdf_link")
    search_fields = ("number", "user__email", "billing_name")
    date_hierarchy = "issued_at"
    list_select_related = ("user",)
    readonly_fields = ("number", "user", "payment", "subtotal", "tax_amount", "total", "currency", "issued_at", "pdf")

    @admin.display(description="PDF")
    def pdf_link(self, obj):
        return format_html('<a href="{}">PDF</a>', reverse("billing:invoice_pdf", args=[obj.number]))

    def has_add_permission(self, request):
        return False


@admin.register(YoutubeBridge)
class YoutubeBridgeAdmin(admin.ModelAdmin):
    """État envoyé au service YouTube Uploader par le pont signé. Action « Renvoyer » si un envoi a échoué."""
    list_display = ("user", "offer", "email", "delivered", "account_created", "attempts", "sent_at", "last_error")
    list_filter = ("offer", "delivered")
    search_fields = ("user__email", "email")
    readonly_fields = ("user", "offer", "email", "period_end", "delivered", "account_created", "attempts", "last_error",
                       "sent_at", "delivered_at")
    actions = ("resend",)

    def has_add_permission(self, request):
        return False

    @admin.action(description=_("Renvoyer l'état au service YouTube Uploader"))
    def resend(self, request, queryset):
        from .ponts import BridgeError, send

        ok = 0
        for bridge in queryset.select_related("user"):
            try:
                send(bridge.user)
                ok += 1
            except BridgeError:
                continue
        self.message_user(request, _("%(ok)s état(s) reçu(s) par le service sur %(total)s.") % {"ok": ok, "total": queryset.count()},
                          messages.SUCCESS if ok else messages.WARNING)
