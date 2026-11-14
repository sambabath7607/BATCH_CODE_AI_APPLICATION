from django.contrib import admin, messages
from django.utils import timezone

from . import services
from .models import DocumentSession, ListeAttente, MessageSession, Reservation, SessionFormation


class DocumentInline(admin.TabularInline):
    model = DocumentSession
    extra = 0


class MessageInline(admin.StackedInline):
    model = MessageSession
    extra = 0
    readonly_fields = ("envoye_le",)
    verbose_name_plural = "Messages aux participants (envoyés par courriel à l'enregistrement)"


class ReservationInline(admin.TabularInline):
    model = Reservation
    extra = 0
    fields = ("user", "statut", "montant", "payee_le")
    readonly_fields = ("user", "statut", "montant", "payee_le")
    can_delete = False
    verbose_name_plural = "Réservations (pour un désistement : liste « Réservations », action « Annuler »)"

    def has_add_permission(self, request, obj=None):
        return False


class AttenteInline(admin.TabularInline):
    model = ListeAttente
    extra = 0
    fields = ("user", "created_at", "prevenu_le", "offre_jusqu_au")
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(SessionFormation)
class SessionFormationAdmin(admin.ModelAdmin):
    """Seul l'administrateur crée les sessions : elles ne se créent que dans l'administration."""
    list_display = ("titre", "date_debut", "date_limite", "places_vendues", "statut", "publiee")
    list_filter = ("publiee", "fermee")
    search_fields = ("titre",)
    exclude = ("slug",)
    inlines = [ReservationInline, AttenteInline, DocumentInline, MessageInline]

    @admin.display(description="Places payées")
    def places_vendues(self, obj):
        return f"{obj.places_payees()} / {obj.places}"

    @admin.display(description="Inscriptions")
    def statut(self, obj):
        if obj.inscriptions_ouvertes():
            return "Ouvertes"
        if obj.est_complete():
            return "Complète"
        return "Fermées"

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_platform_admin

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    has_add_permission = has_change_permission = has_delete_permission = has_view_permission

    def save_formset(self, request, form, formset, change):
        super().save_formset(request, form, formset, change)
        if formset.model is MessageSession:          # un nouveau message est envoyé aux participants
            session = form.instance
            destinataires = [r.user.email for r in session.participants().select_related("user") if r.user.email]
            for message in session.messages.filter(envoye_le=None):
                services._envoyer(f"[{session.titre}] {message.sujet}",
                                  f"{message.texte}\n\nVotre espace : {request.build_absolute_uri(session.get_absolute_url())}espace/\n",
                                  destinataires)
                message.envoye_le = timezone.now()
                message.save(update_fields=["envoye_le"])
                self.message_user(request, f"Message « {message.sujet} » envoyé à {len(destinataires)} participant(s).")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("user", "session", "statut", "montant", "payee_le")
    list_filter = ("statut", "session")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("session", "user", "statut", "montant", "stripe_session_id", "expire_le", "payee_le")
    actions = ["annuler"]

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_platform_admin

    has_view_permission = has_change_permission = lambda self, request, obj=None: self.has_module_permission(request)

    def has_add_permission(self, request):
        return False

    @admin.action(description="Annuler (désistement) et prévenir la liste d'attente")
    def annuler(self, request, queryset):
        for reservation in queryset.select_related("session"):
            suivant = services.annuler_reservation(reservation)
            texte = f"Réservation de {reservation.user} annulée."
            if suivant:
                texte += f" {suivant.user} (liste d'attente) a été prévenu et a 48 heures pour payer."
            self.message_user(request, texte, messages.SUCCESS)
        self.message_user(request, "Pensez à rembourser le paiement dans votre tableau de bord Stripe.", messages.WARNING)
