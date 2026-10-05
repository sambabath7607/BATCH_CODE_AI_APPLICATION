import hashlib
import secrets

from django.conf import settings
from django.db import models


class ApiToken(models.Model):
    """Jeton d'accès de l'application mobile. Seule l'empreinte est conservée en base."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="api_tokens")
    key_hash = models.CharField(max_length=64, unique=True)
    device = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    @staticmethod
    def hash(key):
        return hashlib.sha256(key.encode()).hexdigest()

    @classmethod
    def issue(cls, user, device=""):
        key = secrets.token_urlsafe(40)
        cls.objects.create(user=user, key_hash=cls.hash(key), device=device[:80])
        return key
