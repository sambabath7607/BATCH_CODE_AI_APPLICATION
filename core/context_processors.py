from django.conf import settings

from .divisions import BRAND_NAME, BRAND_POSITIONING, all_divisions


def platform(request):
    """Marque, divisions et liens sociaux disponibles dans tous les gabarits (menu, pied de page)."""
    return {"BRAND_NAME": BRAND_NAME, "BRAND_POSITIONING": BRAND_POSITIONING, "DIVISIONS": all_divisions(),
            "LINKEDIN_URL": settings.LINKEDIN_URL, "GITHUB_URL": settings.GITHUB_URL,
            # Service YouTube Uploader (inscription gratuite, connexion avec le même courriel)
            "YOUTUBE_UPLOADER_SLUG": settings.YOUTUBE_UPLOADER_SLUG, "YOUTUBE_UPLOADER_URL": settings.YOUTUBE_UPLOADER_URL}
