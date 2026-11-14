import csv

from django.contrib import admin, messages
from django.http import HttpResponse
from django.template.response import TemplateResponse

from . import newsletter as service
from .models import ContactMessage, Newsletter, Subscriber


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "created_at", "handled")
    list_filter = ("handled",)
    search_fields = ("subject", "name", "email", "message")
    readonly_fields = ("name", "email", "subject", "message", "created_at")


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "active", "created_at")
    list_filter = ("active",)
    search_fields = ("email",)
    actions = ["export_csv"]

    @admin.action(description="Exporter les abonnés sélectionnés (CSV)")
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="abonnes.csv"'
        writer = csv.writer(response)
        writer.writerow(["courriel", "actif", "inscrit_le"])
        for sub in queryset:
            writer.writerow([sub.email, sub.active, sub.created_at.isoformat()])
        return response


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    """Écrire une infolettre, s'envoyer un essai, puis l'envoyer aux abonnés (actions de la liste)."""
    list_display = ("subject", "created_at", "statut", "envoyes")
    readonly_fields = ("created_at", "started_at", "finished_at")
    actions = ["envoyer_essai", "envoyer_aux_abonnes"]

    @admin.display(description="Statut")
    def statut(self, obj):
        if obj.finished_at:
            return f"Envoyée le {obj.finished_at:%d/%m/%Y à %H:%M}"
        if obj.started_at:
            return f"En cours : encore {service.pending_subscribers(obj).count()} abonné(s)"
        return "Brouillon (pas encore envoyée)"

    @admin.display(description="Envoyée à")
    def envoyes(self, obj):
        return obj.deliveries.count()

    def get_readonly_fields(self, request, obj=None):
        # une infolettre déjà partie ne se modifie plus : les abonnés restants doivent recevoir le même texte
        if obj and obj.started_at:
            return ("subject", "body", *self.readonly_fields)
        return self.readonly_fields

    @admin.action(description="M'envoyer un essai (à mon adresse)")
    def envoyer_essai(self, request, queryset):
        if not request.user.email:
            self.message_user(request, "Votre compte n'a pas d'adresse courriel : ajoutez-en une pour recevoir l'essai.",
                              messages.ERROR)
            return
        for lettre in queryset:
            try:
                service.send_test(lettre, request.user.email)
            except Exception as exc:
                self.message_user(request, f"Essai de « {lettre} » impossible : {exc}", messages.ERROR)
                return
        self.message_user(request, f"Essai envoyé à {request.user.email}. Vérifiez votre boîte de réception "
                                   "(et les indésirables).", messages.SUCCESS)

    @admin.action(description="Envoyer aux abonnés (ou continuer l'envoi)")
    def envoyer_aux_abonnes(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(request, "Choisissez une seule infolettre à la fois.", messages.ERROR)
            return None
        lettre = queryset.get()
        restants, quota = service.pending_subscribers(lettre).count(), service.remaining_today()
        if restants == 0:
            self.message_user(request, f"« {lettre} » a déjà été envoyée à tous les abonnés actifs.", messages.WARNING)
            return None
        if quota == 0:
            self.message_user(request, f"La limite de {service.daily_limit()} courriels par 24 heures est atteinte. "
                                       "Réessayez demain : l'envoi reprendra là où il s'est arrêté.", messages.WARNING)
            return None
        if request.POST.get("confirmer") != "oui":  # page de confirmation avant tout envoi
            return TemplateResponse(request, "admin/pages/newsletter/confirmer_envoi.html", {
                **self.admin_site.each_context(request), "title": "Confirmer l'envoi", "lettre": lettre,
                "restants": restants, "maintenant": min(restants, quota), "limite": service.daily_limit(),
                "opts": self.model._meta, "action": "envoyer_aux_abonnes",
                "action_checkbox_name": admin.helpers.ACTION_CHECKBOX_NAME,
            })
        service.start_sending(lettre)
        if restants > quota:
            texte = (f"Envoi lancé : {quota} abonné(s) maintenant. Les {restants - quota} autres demain, avec "
                     "« Envoyer aux abonnés (ou continuer l'envoi) ».")
        else:
            texte = f"Envoi lancé à {restants} abonné(s). Actualisez la page pour suivre la colonne « Envoyée à »."
        self.message_user(request, texte, messages.SUCCESS)
        return None
