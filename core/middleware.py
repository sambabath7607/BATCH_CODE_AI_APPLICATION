"""Identifiant de requête (journaux, en-tête X-Request-ID) et en-têtes de sécurité complémentaires."""
import logging
import re
import threading
import uuid

_local = threading.local()
_VALID = re.compile(r"^[A-Za-z0-9-]{8,64}$")


def current_request_id():
    return getattr(_local, "request_id", "-")


class RequestIdFilter(logging.Filter):
    """Ajoute `request_id` à chaque ligne de journal (« - » hors requête)."""

    def filter(self, record):
        record.request_id = current_request_id()
        return True


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.META.get("HTTP_X_REQUEST_ID", "")
        request.request_id = incoming if _VALID.match(incoming) else uuid.uuid4().hex
        _local.request_id = request.request_id
        try:
            response = self.get_response(request)
        finally:
            _local.request_id = "-"
        response["X-Request-ID"] = request.request_id
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "camera=(), microphone=(self), geolocation=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response


class StaffTwoFactorMiddleware:
    """Comptes d'administration : la double authentification est obligatoire pour ouvrir /admin/
    (réglage REQUIRE_STAFF_2FA, activé par défaut en production). Sinon, redirection vers l'activation de la 2FA."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings
        from django.contrib import messages
        from django.shortcuts import redirect
        from django.utils.translation import gettext

        user = getattr(request, "user", None)
        if (settings.REQUIRE_STAFF_2FA and request.path.startswith("/admin/") and user is not None
                and user.is_authenticated and user.is_staff and not user.totp_enabled):
            messages.warning(request, gettext("Activez la double authentification pour accéder à l'administration."))
            return redirect("accounts:two_factor_setup")
        return self.get_response(request)
