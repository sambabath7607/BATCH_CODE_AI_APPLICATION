from django.utils.translation import gettext
from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # champ piège : invisible pour les humains, rempli par les robots
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError(gettext("Envoi refusé."))
        return ""


class NewsletterForm(forms.Form):
    email = forms.EmailField(label="Courriel")
