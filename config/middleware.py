from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.middleware.locale import LocaleMiddleware
from django.utils import timezone, translation


class LastSeenMiddleware:
    """Note la dernière activité de l'utilisateur connecté (au plus une écriture par minute)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            now = timezone.now()
            if not user.last_seen or now - user.last_seen > timedelta(minutes=1):
                get_user_model().objects.filter(pk=user.pk).update(last_seen=now)
                user.last_seen = now
        return self.get_response(request)


class SiteLocaleMiddleware(LocaleMiddleware):
    """Langue par l'adresse : `/en/…` pour l'anglais, sans préfixe pour le français (Django).

    L'API, qui n'a pas de préfixe, suit l'en-tête Accept-Language (application mobile) ou le témoin de langue.
    Quand l'adresse impose l'anglais, le témoin est aussi posé : les appels AJAX sans préfixe restent dans la même langue.
    """

    def process_request(self, request):
        if request.path_info.startswith("/api/"):
            language = translation.get_language_from_request(request, check_path=False)
            translation.activate(language)
            request.LANGUAGE_CODE = translation.get_language()
            return None
        return super().process_request(request)

    def process_response(self, request, response):
        response = super().process_response(request, response)
        language = translation.get_language_from_path(request.path_info)
        if language and request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME) != language and response.status_code < 400:
            response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language, max_age=settings.LANGUAGE_COOKIE_AGE,
                                samesite=settings.LANGUAGE_COOKIE_SAMESITE)
        return response
