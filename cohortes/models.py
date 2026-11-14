"""Sessions de formation à places limitées.

• L'administrateur crée une session (titre, prix, nombre de places, date limite d'inscription, dates).
• Un étudiant connecté réserve une place en payant (Stripe). Pendant le paiement, la place est retenue 30 minutes.
• La session se ferme toute seule quand toutes les places sont payées, ou à la date limite : l'administrateur reçoit
  alors un courriel avec la liste des participants. On fait la formation avec les inscrits, même si ce n'est pas complet.
• Une fois fermée, on peut s'inscrire sur la liste d'attente. Si un participant se désiste, la première personne de la
  liste est prévenue par courriel et a 48 heures pour payer sa place.
• Les participants n'ont pas accès aux leçons des formations en ligne : l'administrateur leur donne ses propres
  documents et messages, dans l'espace de la session.
"""
import math
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

DUREE_RETENUE = timedelta(minutes=30)     # la place est retenue pendant le paiement (Stripe Checkout : 30 min minimum)
DUREE_OFFRE = timedelta(hours=48)         # délai donné à la personne de la liste d'attente qui reçoit une place


class SessionFormation(models.Model):
    titre = models.CharField("Titre", max_length=200, help_text="Par exemple : Django · Session de novembre")
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    theme = models.ForeignKey(
        "courses.Course", null=True, blank=True, on_delete=models.SET_NULL, related_name="sessions_formation",
        verbose_name="Formation (pour l'affichage seulement)",
        help_text="Facultatif. Les participants n'ont PAS accès aux leçons de cette formation.",
    )
    description = models.TextField("Description", blank=True)
    prix = models.DecimalField("Prix", max_digits=8, decimal_places=2)
    places = models.PositiveIntegerField("Nombre de places")
    date_limite = models.DateTimeField("Date limite d'inscription")
    date_debut = models.DateField("Date de début")
    date_fin = models.DateField("Date de fin", null=True, blank=True)
    publiee = models.BooleanField("Publiée", default=True, help_text="Décochez pour cacher la session du site.")
    fermee = models.BooleanField(
        "Fermée à la main", default=False, help_text="Cochez pour fermer les inscriptions avant la date limite.")
    cloturee_le = models.DateTimeField("Clôturée le", null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date_debut", "pk"]
        verbose_name = "session de formation"
        verbose_name_plural = "sessions de formation"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.titre)[:200] or "session"
            slug, n = base, 2
            while SessionFormation.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("cohortes:detail", args=[self.slug])

    # ---------------------------------------------------------------- les places
    def participants(self):
        return self.reservations.filter(statut=Reservation.Statut.PAYEE)

    def places_payees(self):
        return self.participants().count()

    def places_retenues(self, now=None):
        """Paiements en cours (30 min) et places offertes à la liste d'attente (48 h)."""
        now = now or timezone.now()
        en_cours = self.reservations.filter(statut=Reservation.Statut.EN_ATTENTE, expire_le__gt=now)
        # une place offerte compte tant que la personne n'a pas commencé à payer (sinon elle est déjà dans en_cours)
        deja = set(self.reservations.filter(statut__in=[Reservation.Statut.EN_ATTENTE, Reservation.Statut.PAYEE])
                   .values_list("user_id", flat=True))
        offertes = [a for a in self.liste_attente.filter(offre_jusqu_au__gt=now) if a.user_id not in deja]
        return en_cours.count() + len(offertes)

    def places_restantes(self, now=None):
        return max(0, self.places - self.places_payees() - self.places_retenues(now))

    def est_complete(self):
        return self.places_payees() >= self.places

    def date_limite_passee(self, now=None):
        return (now or timezone.now()) >= self.date_limite

    def inscriptions_ouvertes(self, now=None):
        """Ouverte : publiée, pas fermée à la main, avant la date limite, et pas encore complète."""
        return self.publiee and not self.fermee and not self.date_limite_passee(now) and not self.est_complete()

    def jours_avant_cloture(self, now=None):
        reste = (self.date_limite - (now or timezone.now())).total_seconds()
        return max(0, math.ceil(reste / 86400))      # un jour commencé compte : 9 jours et 5 heures → « 10 jours »


class Reservation(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = "attente", "En attente du paiement"
        PAYEE = "payee", "Payée"
        ANNULEE = "annulee", "Annulée"

    session = models.ForeignKey(SessionFormation, on_delete=models.CASCADE, related_name="reservations")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservations_formation")
    statut = models.CharField(max_length=8, choices=Statut.choices, default=Statut.EN_ATTENTE)
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    stripe_session_id = models.CharField(max_length=255, blank=True)
    expire_le = models.DateTimeField("Place retenue jusqu'au")
    payee_le = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "réservation"
        constraints = [models.UniqueConstraint(
            fields=["session", "user"], condition=models.Q(statut__in=["attente", "payee"]),
            name="une_reservation_active_par_personne")]

    def __str__(self):
        return f"{self.user} · {self.session} ({self.get_statut_display()})"


class ListeAttente(models.Model):
    session = models.ForeignKey(SessionFormation, on_delete=models.CASCADE, related_name="liste_attente")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listes_attente")
    created_at = models.DateTimeField("Inscrit le", auto_now_add=True)
    prevenu_le = models.DateTimeField("Prévenu le", null=True, blank=True)
    offre_jusqu_au = models.DateTimeField("Place offerte jusqu'au", null=True, blank=True)

    class Meta:
        ordering = ["created_at", "pk"]
        verbose_name = "inscription sur la liste d'attente"
        verbose_name_plural = "liste d'attente"
        constraints = [models.UniqueConstraint(fields=["session", "user"], name="une_place_en_attente_par_personne")]

    def __str__(self):
        return f"{self.user} · {self.session}"

    def offre_active(self, now=None):
        return bool(self.offre_jusqu_au and self.offre_jusqu_au > (now or timezone.now()))


class DocumentSession(models.Model):
    """Un document que l'administrateur donne aux participants (PDF, PowerPoint…), téléchargé par une vue protégée."""
    session = models.ForeignKey(SessionFormation, on_delete=models.CASCADE, related_name="documents")
    titre = models.CharField("Titre", max_length=200)
    fichier = models.FileField("Fichier", upload_to="sessions_formation/documents/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "document"

    def __str__(self):
        return self.titre


class MessageSession(models.Model):
    """Un message de l'administrateur aux participants : affiché dans l'espace et envoyé par courriel."""
    session = models.ForeignKey(SessionFormation, on_delete=models.CASCADE, related_name="messages")
    sujet = models.CharField("Sujet", max_length=200)
    texte = models.TextField("Message")
    envoye_le = models.DateTimeField("Envoyé le", null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "message aux participants"
        verbose_name_plural = "messages aux participants"

    def __str__(self):
        return self.sujet
