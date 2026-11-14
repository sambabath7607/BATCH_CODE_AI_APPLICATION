from django.contrib import admin

from .models import SupportTicket, TicketMessage


class MessageInline(admin.StackedInline):
    model = TicketMessage
    extra = 1
    fields = ("author", "body", "is_staff_reply", "created_at")
    readonly_fields = ("created_at",)
    raw_id_fields = ("author",)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("__str__", "user", "category", "priority", "status", "assigned_to", "updated_at")
    list_filter = ("status", "priority", "category")
    list_editable = ("priority", "status")
    search_fields = ("subject", "user__email", "messages__body")
    raw_id_fields = ("user", "assigned_to")
    inlines = [MessageInline]
    date_hierarchy = "created_at"

    def save_formset(self, request, form, formset, change):
        """Une réponse ajoutée dans l'administration prévient le client."""
        from notifications.services import Msg, notify

        instances = formset.save(commit=False)
        for message in instances:
            if message.pk is None:
                message.author = message.author or request.user
                message.is_staff_reply = True
                message.save()
                ticket = message.ticket
                ticket.status = SupportTicket.Status.ANSWERED
                ticket.save(update_fields=["status", "updated_at"])
                notify(ticket.user, Msg("Réponse du support"), Msg("Nouvelle réponse à votre ticket %(number)s.", number=ticket.number),
                       url=ticket.get_absolute_url(), email=True)
            else:
                message.save()
        formset.save_m2m()
