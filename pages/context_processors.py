from django.conf import settings

from accounts.oauth import enabled_providers


def site(request):
    return {
        "PYODIDE_BASE_URL": settings.PYODIDE_BASE_URL,
        "YOUTUBE_URL": settings.YOUTUBE_URL,
        "COMPANY_NAME": settings.COMPANY_NAME,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "LEGAL_REVIEWED": settings.LEGAL_REVIEWED,
        "REQUIRE_VERIFIED_EMAIL": settings.REQUIRE_VERIFIED_EMAIL,
        "SOCIAL_PROVIDERS": enabled_providers(),
        "TEACHER_SIGNUP_ENABLED": settings.TEACHER_SIGNUP_ENABLED,
    }
