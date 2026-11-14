from django.utils.translation import gettext_lazy
from django.db import models


class ContactMessage(models.Model):
    name = models.CharField("Nom", max_length=120)
    email = models.EmailField("Courriel")
    subject = models.CharField("Sujet", max_length=160)
    message = models.TextField("Message", max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(gettext_lazy("Traité"), default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} · {self.email}"


class Subscriber(models.Model):
    email = models.EmailField("Courriel", unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(gettext_lazy("Abonné"), default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.email


class Newsletter(models.Model):
    """Une infolettre écrite dans l'administration et envoyée aux abonnés actifs (voir pages/newsletter.py)."""
    subject = models.CharField("Sujet", max_length=200)
    body = models.TextField("Message", help_text="Texte simple. Le lien de désabonnement est ajouté automatiquement à la fin.")
    created_at = models.DateTimeField("Créée le", auto_now_add=True)
    started_at = models.DateTimeField("Envoi commencé le", null=True, blank=True, editable=False)
    finished_at = models.DateTimeField("Envoi terminé le", null=True, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "infolettre"
        verbose_name_plural = "infolettres"

    def __str__(self):
        return self.subject


class NewsletterDelivery(models.Model):
    """Un envoi d'une infolettre à un abonné : jamais deux fois le même, et l'envoi peut reprendre là où il s'est arrêté."""
    newsletter = models.ForeignKey(Newsletter, on_delete=models.CASCADE, related_name="deliveries")
    subscriber = models.ForeignKey(Subscriber, on_delete=models.CASCADE, related_name="deliveries")
    sent_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["newsletter", "subscriber"], name="une_infolettre_par_abonne")]
