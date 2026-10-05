from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("course", "price", "platform_fee", "instructor_earning")
    show_change_link = False
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "user", "status", "total", "created_at", "paid_at")
    list_filter = ("status",)
    search_fields = ("user__username", "user__email", "stripe_session_id")
    inlines = [OrderItemInline]


from django.contrib import messages as dj_messages

from .models import Coupon, InstallmentPlan, Membership, OrderItemShare, Payout, RefundRequest, ShareTransfer, Wishlist
from .services import approve_refund, reject_refund


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "percent_off", "amount_off", "course", "active", "used_count", "max_uses", "valid_to")
    list_filter = ("active",)
    search_fields = ("code",)


@admin.register(RefundRequest)
class RefundRequestAdmin(admin.ModelAdmin):
    list_display = ("order", "user", "status", "auto_decided", "created_at", "decided_at")
    list_filter = ("status",)
    readonly_fields = ("order", "user", "reason", "auto_decided", "created_at", "decided_at")
    actions = ["accept", "refuse"]

    @admin.action(description="Accepter et rembourser (Stripe)")
    def accept(self, request, queryset):
        for req in queryset.filter(status=RefundRequest.Status.PENDING):
            try:
                approve_refund(req)
            except Exception as exc:  # affichage à l'administrateur, rien n'est perdu
                self.message_user(request, f"{req.order.number} : {exc}", dj_messages.ERROR)
            else:
                self.message_user(request, f"{req.order.number} remboursée.")

    @admin.action(description="Refuser")
    def refuse(self, request, queryset):
        for req in queryset.filter(status=RefundRequest.Status.PENDING):
            reject_refund(req)


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ("instructor", "amount", "paid_at", "reference")
    search_fields = ("instructor__username", "reference")


admin.site.register(Wishlist)


@admin.register(OrderItemShare)
class OrderItemShareAdmin(admin.ModelAdmin):
    list_display = ("item", "teacher", "lessons", "amount", "transferred")
    search_fields = ("teacher__username", "item__order__id")
    readonly_fields = ("item", "teacher", "lessons", "amount", "transferred")


@admin.register(ShareTransfer)
class ShareTransferAdmin(admin.ModelAdmin):
    list_display = ("stripe_transfer_id", "share", "amount", "reversed", "created_at")
    list_filter = ("reversed",)


admin.site.register(Membership)
admin.site.register(InstallmentPlan)
