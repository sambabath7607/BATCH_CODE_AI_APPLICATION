from django.utils.translation import gettext
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def instructor_required(view):
    """Réserve une vue aux professeurs (et aux superutilisateurs)."""

    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_instructor:
            raise PermissionDenied(gettext("Cet espace est réservé aux professeurs."))
        return view(request, *args, **kwargs)

    return wrapper


def admin_required(view):
    """Réserve une vue aux administrateurs de la plateforme."""

    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_platform_admin:
            raise PermissionDenied(gettext("Cet espace est réservé aux administrateurs."))
        return view(request, *args, **kwargs)

    return wrapper
