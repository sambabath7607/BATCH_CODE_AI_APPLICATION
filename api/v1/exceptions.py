"""Erreurs uniformes de l'API v1 :
    {"error": {"code": "validation_error", "message": "…", "details": {...}}}
L'ancienne API (/api/…, application mobile) garde le format DRF habituel {"detail": "…"}."""
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.views import exception_handler as drf_handler

CODES = {
    status.HTTP_400_BAD_REQUEST: "validation_error",
    status.HTTP_401_UNAUTHORIZED: "not_authenticated",
    status.HTTP_403_FORBIDDEN: "permission_denied",
    status.HTTP_404_NOT_FOUND: "not_found",
    status.HTTP_405_METHOD_NOT_ALLOWED: "method_not_allowed",
    status.HTTP_409_CONFLICT: "conflict",
    status.HTTP_429_TOO_MANY_REQUESTS: "rate_limited",
}


class Conflict(exceptions.APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Conflit avec l'état actuel de la ressource."
    default_code = "conflict"


class ServiceUnavailable(exceptions.APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Service momentanément indisponible."
    default_code = "service_unavailable"


def handler(exc, context):
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()
    response = drf_handler(exc, context)
    if response is None:  # erreur imprévue : journalisée par Django, réponse générique sans détail interne
        return None
    data = response.data
    if isinstance(data, dict) and set(data) == {"detail"}:
        message, details = str(data["detail"]), {}
    else:
        message, details = "Certaines données sont invalides.", data
    code = getattr(getattr(exc, "detail", None), "code", None) if not isinstance(getattr(exc, "detail", None), (dict, list)) else None
    response.data = {"error": {"code": code or CODES.get(response.status_code, "error"), "message": message, "details": details}}
    return response


class V1Mixin:
    """À hériter par toutes les vues v1 : format d'erreur uniforme + version d'API."""

    def get_exception_handler(self):
        return handler
