from django.utils.translation import gettext_lazy
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Utilisateur unique de la plateforme, distingué par son rôle."""

    class Role(models.TextChoices):
        """Rôle principal. « Visitor » = visiteur non connecté (pas de compte). D'autres rôles s'ajoutent
        sans code avec le modèle `Role` (rôles supplémentaires), voir accounts/roles.py."""
        USER = "user", gettext_lazy("Utilisateur")
        STUDENT = "student", gettext_lazy("Étudiant")
        CUSTOMER = "customer", gettext_lazy("Client")
        INSTRUCTOR = "instructor", gettext_lazy("Professeur")
        STAFF = "staff", gettext_lazy("Équipe")
        ADMIN = "admin", gettext_lazy("Administrateur")
        SUPERADMIN = "superadmin", gettext_lazy("Super-administrateur")

    role = models.CharField(max_length=12, choices=Role.choices, default=Role.STUDENT)
    extra_roles = models.ManyToManyField(
        "accounts.Role", blank=True, related_name="users", verbose_name=gettext_lazy("Rôles supplémentaires"),
        help_text=gettext_lazy("Rôles ajoutés au rôle principal (ex. un étudiant qui devient client)."),
    )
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

    STAFF_ROLES = ("staff", "admin", "superadmin")

    def save(self, *args, **kwargs):
        if self.role in self.STAFF_ROLES:
            self.is_staff = True  # accès à l'administration ; les droits viennent des groupes du rôle
        if self.role == self.Role.SUPERADMIN and not self.is_superuser:
            self.role = self.Role.ADMIN  # le super-administrateur est un superutilisateur Django (createsuperuser)
        if self.is_superuser and self.role != self.Role.SUPERADMIN and self.role in self.STAFF_ROLES:
            self.role = self.Role.SUPERADMIN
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
        return self.role in (self.Role.ADMIN, self.Role.SUPERADMIN) or self.is_superuser

    @property
    def is_team_member(self):
        """Membre de l'équipe (staff, admin, super-admin) : support, devis, contenu."""
        return self.role in self.STAFF_ROLES or self.is_superuser

    def has_role(self, *slugs):
        from .roles import has_role

        return has_role(self, *slugs)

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


class Role(models.Model):
    """Rôle de la plateforme. Les rôles système sont créés automatiquement (accounts/roles.py) ;
    l'administrateur peut en ajouter d'autres. Chaque rôle a un groupe Django qui porte ses permissions."""

    slug = models.SlugField(gettext_lazy("Identifiant"), max_length=40, unique=True)
    name = models.CharField(gettext_lazy("Nom"), max_length=80)
    description = models.CharField(gettext_lazy("Description"), max_length=255, blank=True)
    group = models.OneToOneField("auth.Group", null=True, blank=True, on_delete=models.SET_NULL, related_name="platform_role",
                                 verbose_name=gettext_lazy("Groupe de permissions"))
    is_system = models.BooleanField(gettext_lazy("Rôle système"), default=False, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = gettext_lazy("rôle")
        verbose_name_plural = gettext_lazy("rôles")

    def save(self, *args, **kwargs):
        from django.contrib.auth.models import Group

        if self.group_id is None:
            self.group, _ = Group.objects.get_or_create(name=f"Rôle : {self.name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


def _avatar_path(instance, filename):
    import os
    import secrets

    return f"avatars/{instance.user_id}/{secrets.token_hex(6)}{os.path.splitext(filename)[1].lower()}"


class Profile(models.Model):
    """Informations complémentaires d'un compte (client ou étudiant)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(gettext_lazy("Photo"), upload_to=_avatar_path, blank=True)
    company = models.CharField(gettext_lazy("Entreprise"), max_length=150, blank=True)
    job_title = models.CharField(gettext_lazy("Poste"), max_length=120, blank=True)
    phone = models.CharField(gettext_lazy("Téléphone"), max_length=30, blank=True)
    country = models.CharField(gettext_lazy("Pays"), max_length=60, blank=True)
    website = models.URLField(gettext_lazy("Site web"), blank=True)
    marketing_opt_in = models.BooleanField(gettext_lazy("Recevoir les nouveautés par courriel"), default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = gettext_lazy("profil")
        verbose_name_plural = gettext_lazy("profils")

    def __str__(self):
        return f"Profil de {self.user}"
