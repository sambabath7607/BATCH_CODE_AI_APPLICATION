"""Vérification des fichiers téléversés : type réel, extension et taille (sécurité des fichiers)."""
import os

from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext as _

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".md", ".csv", ".json", ".zip"}


def _check_size(upload, max_mb):
    if upload.size > max_mb * 1024 * 1024:
        raise ValidationError(_("Fichier trop lourd (%(max)s Mo au plus).") % {"max": max_mb})


def validate_image_upload(upload, max_mb=5):
    """Accepte seulement une vraie image (vérifiée par Pillow), avec une extension d'image connue."""
    from PIL import Image, UnidentifiedImageError

    _check_size(upload, max_mb)
    ext = os.path.splitext(upload.name)[1].lower()
    if ext not in IMAGE_EXTENSIONS:
        raise ValidationError(_("Format d'image non accepté (JPG, PNG, WebP ou GIF)."))
    try:
        position = upload.tell() if hasattr(upload, "tell") else 0
        Image.open(upload).verify()
        upload.seek(position)
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValidationError(_("Ce fichier n'est pas une image valide.")) from exc


def validate_document_upload(upload, max_mb=20):
    _check_size(upload, max_mb)
    ext = os.path.splitext(upload.name)[1].lower()
    if ext not in DOCUMENT_EXTENSIONS:
        raise ValidationError(_("Type de fichier non accepté."))
    if ext == ".pdf":
        head = upload.read(5)
        upload.seek(0)
        if head != b"%PDF-":
            raise ValidationError(_("Ce fichier n'est pas un PDF valide."))


@deconstructible
class ImageUploadValidator:
    """Pour `validators=[ImageUploadValidator(5)]` d'un ImageField (sérialisable dans les migrations)."""

    def __init__(self, max_mb=5):
        self.max_mb = max_mb

    def __call__(self, upload):
        if hasattr(upload, "content_type") or hasattr(upload, "temporary_file_path"):
            validate_image_upload(upload, self.max_mb)

    def __eq__(self, other):
        return isinstance(other, ImageUploadValidator) and other.max_mb == self.max_mb
