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


def role_required(*slugs):
    """Réserve une vue aux utilisateurs qui ont un des rôles (voir accounts/roles.py). Les visiteurs vont à la connexion."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not request.user.has_role(*slugs):
                raise PermissionDenied(gettext("Vous n'avez pas accès à cette page."))
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


staff_required = role_required("staff")


# --- Permissions de l'API (Django REST Framework) ---
from rest_framework.permissions import SAFE_METHODS, BasePermission  # noqa: E402


class HasRole(BasePermission):
    """Usage : permission_classes = [HasRole.for_roles("staff")]."""

    roles = ()
    message = "Rôle insuffisant."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.has_role(*self.roles))

    @classmethod
    def for_roles(cls, *roles):
        return type(f"HasRole_{'_'.join(roles)}", (cls,), {"roles": roles})


class IsOwner(BasePermission):
    """L'objet appartient à l'utilisateur (attribut `user` ou `owner`) ; l'équipe peut le lire."""

    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, "user", None) or getattr(obj, "owner", None)
        if owner == request.user:
            return True
        return request.method in SAFE_METHODS and request.user.has_role("staff")
