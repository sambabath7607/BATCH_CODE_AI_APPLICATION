import json

from django import forms
from django.forms import inlineformset_factory
from django.utils.translation import gettext_lazy as _

from .engine import ACTIONS
from .models import Integration, Workflow, WorkflowStep


class JSONTextField(forms.CharField):
    """Champ texte qui accepte un objet JSON (vide = {})."""

    widget = forms.Textarea(attrs={"rows": 3, "class": "mono", "spellcheck": "false"})

    def prepare_value(self, value):
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False, indent=1) if value else ""
        return value

    def to_python(self, value):
        value = (value or "").strip()
        if not value:
            return {}
        try:
            data = json.loads(value)
        except json.JSONDecodeError as exc:
            raise forms.ValidationError(_("JSON invalide : %(err)s"), params={"err": exc.msg}) from exc
        if not isinstance(data, dict):
            raise forms.ValidationError(_("Un objet JSON est attendu, par exemple {\"cle\": \"valeur\"}."))
        if len(json.dumps(data)) > 20_000:
            raise forms.ValidationError(_("Paramètres trop longs."))
        return data


class WorkflowForm(forms.ModelForm):
    class Meta:
        model = Workflow
        fields = ("name", "description", "trigger_type", "schedule_minutes", "event_name", "require_signature", "max_retries", "status")
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}

    def clean(self):
        data = super().clean()
        if data.get("trigger_type") == Workflow.Trigger.SCHEDULE and not data.get("schedule_minutes"):
            self.add_error("schedule_minutes", _("Indiquez la fréquence en minutes."))
        if data.get("schedule_minutes") is not None and data["schedule_minutes"] < 5:
            self.add_error("schedule_minutes", _("5 minutes au minimum."))
        if data.get("trigger_type") == Workflow.Trigger.EVENT and not data.get("event_name"):
            self.add_error("event_name", _("Choisissez un événement."))
        if (data.get("max_retries") or 0) > 5:
            self.add_error("max_retries", _("5 nouvelles tentatives au maximum."))
        return data


class StepForm(forms.ModelForm):
    action = forms.ChoiceField(label=_("Action"), required=False, choices=[("", "—")] + [(k, v[1]) for k, v in ACTIONS.items()])
    config = JSONTextField(label=_("Paramètres (JSON)"), required=False)

    class Meta:
        model = WorkflowStep
        fields = ("position", "name", "kind", "action", "integration", "config", "condition_field", "condition_operator",
                  "condition_value", "on_false")

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["integration"].queryset = Integration.objects.filter(owner=owner, is_active=True) if owner else Integration.objects.none()

    def clean(self):
        data = super().clean()
        if data.get("DELETE"):
            return data
        if data.get("kind") == WorkflowStep.Kind.ACTION and not data.get("action"):
            self.add_error("action", _("Choisissez une action."))
        if data.get("kind") == WorkflowStep.Kind.CONDITION and not (data.get("condition_field") and data.get("condition_operator")):
            self.add_error("condition_field", _("Indiquez le champ et l'opérateur."))
        return data


StepFormSet = inlineformset_factory(Workflow, WorkflowStep, form=StepForm, extra=1, can_delete=True, max_num=30)


class IntegrationForm(forms.ModelForm):
    config = JSONTextField(label=_("Réglages (JSON)"), required=False)
    secret = forms.CharField(label=_("Secret (jeton, URL de webhook…)"), required=False, strip=True,
                             widget=forms.PasswordInput(render_value=False, attrs={"autocomplete": "new-password"}),
                             help_text=_("Chiffré avant d'être enregistré. Laissez vide pour garder le secret actuel."))

    class Meta:
        model = Integration
        fields = ("name", "kind", "config", "is_active")

    def save(self, commit=True):
        integration = super().save(commit=False)
        if self.cleaned_data.get("secret"):
            integration.set_secret(self.cleaned_data["secret"])
        if commit:
            integration.save()
        return integration
