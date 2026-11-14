from django import forms
from django.utils.translation import gettext_lazy as _

from core.divisions import Division

from .models import QuoteRequest, ServicePackage


class QuoteRequestForm(forms.ModelForm):
    """Demande de devis. Le champ « website » est un piège à robots (doit rester vide)."""

    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
                              label=_("Laissez ce champ vide"))
    division = forms.ChoiceField(label=_("Division"), required=False, choices=[("", _("Je ne sais pas"))] + list(Division.choices))
    package = forms.ModelChoiceField(label=_("Forfait"), required=False, queryset=ServicePackage.objects.filter(is_active=True),
                                     empty_label=_("Projet sur mesure"))

    class Meta:
        model = QuoteRequest
        fields = ("name", "email", "company", "phone", "division", "package", "budget", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 6, "maxlength": 4000})}

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 20:
            raise forms.ValidationError(_("Décrivez votre besoin en quelques phrases (20 caractères au moins)."))
        return message

    def clean(self):
        data = super().clean()
        if data.get("website"):
            raise forms.ValidationError(_("Demande refusée."))
        return data
