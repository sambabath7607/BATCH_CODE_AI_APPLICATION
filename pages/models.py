from django.utils.translation import gettext_lazy
from django.db import models


class ContactMessage(models.Model):
    name = models.CharField("Nom", max_length=120)
    email = models.EmailField("Courriel")
    subject = models.CharField("Sujet", max_length=160)
    message = models.TextField("Message", max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(gettext_lazy("Traité"), default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} · {self.email}"


class Subscriber(models.Model):
    email = models.EmailField("Courriel", unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(gettext_lazy("Abonné"), default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.email
