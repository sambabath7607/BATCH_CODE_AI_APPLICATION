from django.utils.translation import gettext, gettext_lazy
from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """Inscription publique : étudiant, ou professeur si TEACHER_SIGNUP_ENABLED=1."""

    ROLE_CHOICES = [
        (User.Role.STUDENT, "Je veux apprendre"),
        (User.Role.INSTRUCTOR, "Je veux enseigner"),
    ]

    role = forms.ChoiceField(choices=ROLE_CHOICES, label="Je suis")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not settings.TEACHER_SIGNUP_ENABLED:
            # Le choix du rôle disparaît : tout nouveau compte est étudiant.
            del self.fields["role"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(gettext("Un compte existe déjà avec ce courriel."))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.role = self.cleaned_data.get("role", User.Role.STUDENT)
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "bio", "show_on_leaderboard")


class ProfileDetailsForm(forms.ModelForm):
    """Champs du profil (entreprise, téléphone…). La photo est vérifiée : image, 2 Mo au plus."""

    class Meta:
        from .models import Profile

        model = Profile
        fields = ("avatar", "company", "job_title", "phone", "country", "website", "marketing_opt_in")

    def clean_avatar(self):
        from core.validators import validate_image_upload

        avatar = self.cleaned_data.get("avatar")
        if avatar and hasattr(avatar, "content_type"):
            validate_image_upload(avatar, max_mb=2)
        return avatar


from django.contrib.auth.forms import AuthenticationForm  # noqa: E402

from . import security  # noqa: E402


class ThrottledAuthenticationForm(AuthenticationForm):
    """Connexion avec blocage temporaire après trop d'échecs (par compte et par adresse IP)."""

    def clean(self):
        username = self.data.get("username", "")
        ip = security.client_ip(self.request)
        if security.is_locked(username, ip):
            raise forms.ValidationError(
                gettext("Trop de tentatives. Réessayez dans %(lock_minutes)s minutes.") % {"lock_minutes": security.LOCK_MINUTES}, code="locked"
            )
        try:
            return super().clean()
        except forms.ValidationError:
            security.record_failure(username, ip)
            raise


class TotpCodeForm(forms.Form):
    code = forms.CharField(label=gettext_lazy("Code à 6 chiffres"), max_length=10, widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}))


class PasswordConfirmForm(forms.Form):
    password = forms.CharField(label=gettext_lazy("Mot de passe"), widget=forms.PasswordInput)
