from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from courses.models import Course


class _Base(Sitemap):
    i18n = True            # une entrée par langue…
    alternates = True      # …avec les balises hreflang
    x_default = True       # le français (sans préfixe) sert de version par défaut
    @property
    def protocol(self):
        return "https" if str(getattr(settings, "SITE_URL", "")).startswith("https") else "http"


class StaticPages(_Base):
    priority = 0.6
    changefreq = "weekly"

    def items(self):
        return [
            "pages:home", "courses:list", "pages:playground", "pages:projects",
            "pages:resources", "pages:about", "pages:faq", "pages:contact",
            "pages:terms", "pages:privacy", "pages:refund_policy", "learning:paths", "marketplace:membership", "learning:leaderboard",
        ]

    def location(self, item):
        return reverse(item)


class Courses(_Base):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return Course.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {"pages": StaticPages, "courses": Courses}
