"""Batch Academy n'a pas de table propre : le contenu est dans `courses`, l'apprentissage dans `learning`.
`Certificate` est une vue (proxy) des inscriptions qui ont un certificat, pour les gérer dans l'administration."""
from django.db import models
from django.utils.translation import gettext_lazy as _

from learning.models import Enrollment


class CertificateManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(certificate_code__isnull=False)


class Certificate(Enrollment):
    objects = CertificateManager()

    class Meta:
        proxy = True
        verbose_name = _("certificat")
        verbose_name_plural = _("certificats")
