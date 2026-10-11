from django.utils.translation import gettext_lazy
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Utilisateur unique de la plateforme, distingué par son rôle."""

    class Role(models.TextChoices):
        STUDENT = "student", gettext_lazy("Étudiant")
        INSTRUCTOR = "instructor", gettext_lazy("Professeur")
        ADMIN = "admin", gettext_lazy("Administrateur")

    role = models.CharField(max_length=12, choices=Role.choices, default=Role.STUDENT)
    bio = models.TextField(gettext_lazy("Présentation"), blank=True)
    email = models.EmailField(gettext_lazy("Courriel"), unique=True)
    email_verified = models.BooleanField(gettext_lazy("Courriel vérifié"), default=False)
    totp_secret = models.CharField(max_length=64, blank=True, editable=False)
    totp_enabled = models.BooleanField(gettext_lazy("Double authentification"), default=False)
    totp_last_counter = models.BigIntegerField(default=0, editable=False)
    stripe_account_id = models.CharField(max_length=64, blank=True, editable=False)
    stripe_payouts_enabled = models.BooleanField("Versements Stripe actifs", default=False, editable=False)
    show_on_leaderboard = models.BooleanField(
        gettext_lazy("Apparaître dans le classement public"), default=False,
        help_text=gettext_lazy("Votre nom d'utilisateur et vos points seront visibles par tous. Désactivé par défaut."),
    )

    language = models.CharField(max_length=5, blank=True, editable=False)  # langue des courriels et notifications
    last_seen = models.DateTimeField(gettext_lazy("Dernière activité"), null=True, blank=True, editable=False)

    ONLINE_MINUTES = 5  # actif dans les 5 dernières minutes = « en ligne »

    def save(self, *args, **kwargs):
        if not self.language:
            from django.utils import translation
            current = (translation.get_language() or settings.LANGUAGE_CODE)[:2]
            self.language = current if current in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE
        super().save(*args, **kwargs)

    @property
    def is_instructor(self):
        return self.role == self.Role.INSTRUCTOR or self.is_superuser

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_platform_admin(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def is_online(self):
        from datetime import timedelta

        from django.utils import timezone

        return bool(self.last_seen and self.last_seen >= timezone.now() - timedelta(minutes=self.ONLINE_MINUTES))

    def __str__(self):
        return self.get_full_name() or self.username


class LoginFailure(models.Model):
    """Échec de connexion, pour limiter les essais (compte et adresse IP). Sert aussi de compteur
    pour la limite des demandes (clés « rl:… », voir accounts.security.rate_limited)."""

    key = models.CharField(max_length=160, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)


class SocialAccount(models.Model):
    """Compte Google ou GitHub lié à un utilisateur."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="social_accounts")
    provider = models.CharField(max_length=20)
    uid = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["provider", "uid"], name="one_account_per_provider_uid")]
