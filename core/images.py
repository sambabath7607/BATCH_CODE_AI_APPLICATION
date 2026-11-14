"""Optimisation des images téléversées : redimensionnées (côté maximal), métadonnées EXIF retirées, recompressées.

Branché par signal pre_save sur les champs image des nouveaux modules (logos, captures, couvertures du blog, photos de profil).
Une image déjà enregistrée n'est pas retraitée ; une erreur d'optimisation n'empêche jamais l'enregistrement.
"""
import logging
from io import BytesIO

from django.core.files.base import ContentFile
from django.db.models.signals import pre_save

logger = logging.getLogger(__name__)

# (application.Modèle, champ, côté maximal en pixels)
OPTIMIZED_FIELDS = [
    ("catalog.Product", "logo", 512),
    ("catalog.ProductImage", "image", 1920),
    ("content.BlogPost", "cover", 1600),
    ("accounts.Profile", "avatar", 400),
]


def optimize(field_file, max_side):
    """Renvoie un ContentFile optimisé, ou None si l'image n'a pas besoin d'être modifiée."""
    from PIL import Image, ImageOps

    field_file.seek(0)
    image = Image.open(field_file)
    fmt = (image.format or "PNG").upper()
    if fmt == "GIF":  # les GIF animés sont laissés tels quels
        return None
    image = ImageOps.exif_transpose(image)
    image.thumbnail((max_side, max_side))
    out = BytesIO()
    if fmt in ("JPEG", "JPG"):
        image.convert("RGB").save(out, "JPEG", quality=85, optimize=True, progressive=True)
    elif fmt == "WEBP":
        image.save(out, "WEBP", quality=85)
    else:
        image.save(out, "PNG", optimize=True)
    return ContentFile(out.getvalue())


def _make_handler(field_name, max_side):
    def handler(sender, instance, raw=False, **kwargs):
        if raw:
            return
        field_file = getattr(instance, field_name)
        if not field_file or getattr(field_file, "_committed", True):
            return  # rien de nouveau
        try:
            optimized = optimize(field_file.file, max_side)
        except Exception:
            logger.warning("Image %s.%s non optimisée", sender.__name__, field_name, exc_info=True)
            return
        if optimized is not None:
            name = field_file.name
            field_file.file = optimized
            field_file.name = name
    return handler


def connect():
    from django.apps import apps

    for label, field_name, max_side in OPTIMIZED_FIELDS:
        model = apps.get_model(label)
        pre_save.connect(_make_handler(field_name, max_side), sender=model, weak=False,
                         dispatch_uid=f"optimize-{label}-{field_name}")
