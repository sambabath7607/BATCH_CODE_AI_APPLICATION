from django.utils.translation import gettext, gettext_lazy
from django import forms

from .models import Course, Lesson, Module, Resource, Review

MAX_PDF_BYTES = 20 * 1024 * 1024
MAX_COVER_BYTES = 5 * 1024 * 1024
COVER_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ("title", "subtitle", "category", "level", "price", "cover_image", "description")
        labels = {"title": "Titre", "subtitle": "Sous-titre", "category": gettext_lazy("Catégorie"), "level": "Niveau", "price": "Prix ($)", "cover_image": gettext_lazy("Image de la formation (affichée dans les cartes)"), "description": "Description"}
        help_texts = {"cover_image": gettext_lazy("JPG, PNG ou WebP, 5 Mo maximum. Format paysage conseillé (ex. 1200 × 675).")}
        widgets = {"description": forms.Textarea(attrs={"rows": 6}), "cover_image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"})}

    def clean_cover_image(self):
        image = self.cleaned_data.get("cover_image")
        if image and hasattr(image, "size"):
            if not image.name.lower().endswith(COVER_EXTENSIONS):
                raise forms.ValidationError(gettext("Formats acceptés : JPG, PNG ou WebP."))
            if image.size > MAX_COVER_BYTES:
                raise forms.ValidationError(gettext("L'image dépasse 5 Mo."))
        return image

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError(gettext("Le prix ne peut pas être négatif."))
        if 0 < price < 1:
            raise forms.ValidationError(gettext("Le prix minimum d'un cours payant est de 1,00 $."))
        return price


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ("title", "order", "is_required")
        labels = {"title": gettext_lazy("Titre du module"), "order": "Position", "is_required": "Module obligatoire"}


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ("module", "title", "kind", "order", "content", "code_language", "starter_code", "code_context", "expected_output", "video_url", "video_file", "captions_file", "captions_lang", "pdf_file", "is_preview", "prerequisite")
        labels = {"module": "Module", "title": gettext_lazy("Titre de la leçon"), "kind": gettext_lazy("Type de leçon"), "order": "Position", "content": gettext_lazy("Contenu (texte ou consignes de l'exercice)"), "code_language": gettext_lazy("Langage du code"), "starter_code": gettext_lazy("Code de départ (modifiable par l'étudiant)"), "code_context": gettext_lazy("Contexte (CSS : la page HTML à mettre en forme ; SQL : création des tables et données)"), "expected_output": gettext_lazy("Résultat attendu (facultatif, Python / JavaScript / SQL)"), "video_url": gettext_lazy("Lien de la vidéo (YouTube, Vimeo…)"), "video_file": gettext_lazy("Ou téléverser une vidéo (MP4, WebM)"), "captions_file": gettext_lazy("Sous-titres (fichier .vtt, facultatif)"), "captions_lang": gettext_lazy("Langue des sous-titres (ex. fr, en)"), "pdf_file": gettext_lazy("Fichier PDF"), "is_preview": gettext_lazy("Aperçu gratuit (visible sans achat)"), "prerequisite": gettext_lazy("Leçon à terminer avant celle-ci")}
        widgets = {"content": forms.Textarea(attrs={"rows": 12}), "starter_code": forms.Textarea(attrs={"rows": 8, "spellcheck": "false", "style": "font-family: ui-monospace, Menlo, monospace"}), "code_context": forms.Textarea(attrs={"rows": 6, "spellcheck": "false", "style": "font-family: ui-monospace, Menlo, monospace"}), "expected_output": forms.Textarea(attrs={"rows": 3, "spellcheck": "false", "style": "font-family: ui-monospace, Menlo, monospace"})}

    def __init__(self, *args, course, **kwargs):
        super().__init__(*args, **kwargs)
        self.course = course
        self.fields["module"].queryset = course.modules.all()
        prereqs = Lesson.objects.filter(module__course=course)
        if self.instance.pk:
            prereqs = prereqs.exclude(pk=self.instance.pk)
        self.fields["prerequisite"].queryset = prereqs
        self.fields["code_language"].required = False

    def clean_code_language(self):
        return self.cleaned_data.get("code_language") or Lesson.Language.PYTHON

    def clean_pdf_file(self):
        pdf = self.cleaned_data.get("pdf_file")
        if pdf and hasattr(pdf, "size"):
            if not pdf.name.lower().endswith(".pdf"):
                raise forms.ValidationError(gettext("Seuls les fichiers PDF sont acceptés."))
            if pdf.size > MAX_PDF_BYTES:
                raise forms.ValidationError(gettext("Le PDF dépasse 20 Mo."))
        return pdf

    def clean_video_file(self):
        from .video import validate_video

        upload = self.cleaned_data.get("video_file")
        if upload and hasattr(upload, "size"):
            validate_video(upload)
        return upload

    def clean_captions_file(self):
        from .video import validate_captions

        upload = self.cleaned_data.get("captions_file")
        if upload and hasattr(upload, "size"):
            validate_captions(upload)
        return upload

    def clean(self):
        data = super().clean()
        kind = data.get("kind")
        has_video = data.get("video_url") or data.get("video_file") or self.instance.video_file or self.instance.mux_status
        if kind == Lesson.Kind.VIDEO and not has_video:
            self.add_error("video_url", gettext("Ajoutez un lien, téléversez un fichier vidéo ou envoyez la vidéo à Mux (après avoir enregistré la leçon)."))
        if kind == Lesson.Kind.PDF and not (data.get("pdf_file") or self.instance.pdf_file):
            self.add_error("pdf_file", gettext("Ajoutez le fichier PDF."))
        if kind == Lesson.Kind.CODE and not data.get("content"):
            self.add_error("content", gettext("Écrivez les consignes de l'exercice."))
        if kind == Lesson.Kind.ASSIGNMENT and not data.get("content"):
            self.add_error("content", gettext("Décrivez la consigne du devoir."))
        if kind == Lesson.Kind.TEXT and not data.get("content"):
            self.add_error("content", gettext("Rédigez le contenu de la leçon."))
        return data


class QuestionForm(forms.Form):
    text = forms.CharField(label="Question", widget=forms.Textarea(attrs={"rows": 2}))
    choice_1 = forms.CharField(label=gettext_lazy("Réponse 1"), max_length=300)
    choice_2 = forms.CharField(label=gettext_lazy("Réponse 2"), max_length=300)
    choice_3 = forms.CharField(label=gettext_lazy("Réponse 3"), max_length=300, required=False)
    choice_4 = forms.CharField(label=gettext_lazy("Réponse 4"), max_length=300, required=False)
    correct = forms.ChoiceField(
        label=gettext_lazy("Bonne réponse"), choices=[(str(i), f"Réponse {i}") for i in range(1, 5)]
    )
    explanation = forms.CharField(label="Explication (facultatif)", required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def clean(self):
        data = super().clean()
        correct = data.get("correct")
        if correct and not data.get(f"choice_{correct}"):
            self.add_error("correct", gettext("La bonne réponse doit correspondre à une réponse remplie."))
        return data

    def choices(self):
        correct = int(self.cleaned_data["correct"])
        return [
            (self.cleaned_data[f"choice_{i}"], i == correct)
            for i in range(1, 5)
            if self.cleaned_data.get(f"choice_{i}")
        ]


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ("title", "file")
        labels = {"title": "Titre", "file": "Fichier"}

    def clean_file(self):
        upload = self.cleaned_data["file"]
        if upload.size > MAX_PDF_BYTES:
            raise forms.ValidationError(gettext("Le fichier dépasse 20 Mo."))
        return upload


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        label="Note", coerce=int, choices=[(i, "★" * i) for i in range(5, 0, -1)]
    )

    class Meta:
        model = Review
        fields = ("rating", "comment")
        labels = {"comment": "Commentaire (facultatif)"}
        widgets = {"comment": forms.Textarea(attrs={"rows": 3})}
