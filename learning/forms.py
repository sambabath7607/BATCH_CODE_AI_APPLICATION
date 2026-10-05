from django.utils.translation import gettext, gettext_lazy
from django import forms

from courses.models import Lesson

from .models import Discussion, Reply


class DiscussionForm(forms.ModelForm):
    class Meta:
        model = Discussion
        fields = ("lesson", "title", "body")
        labels = {"lesson": gettext_lazy("Leçon concernée (facultatif)"), "title": "Titre", "body": gettext_lazy("Votre question")}
        widgets = {"body": forms.Textarea(attrs={"rows": 4, "maxlength": 4000})}

    def __init__(self, *args, course=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["lesson"].required = False
        self.fields["lesson"].queryset = Lesson.objects.filter(module__course=course) if course else Lesson.objects.none()
        self.fields["lesson"].empty_label = gettext("Tout le cours")


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ("body",)
        labels = {"body": gettext_lazy("Votre réponse")}
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "maxlength": 4000})}
