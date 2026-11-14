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


class PlatformPages(_Base):
    """Pages des divisions et pages commerciales de la plateforme."""

    priority = 0.9
    changefreq = "weekly"

    def items(self):
        return [
            "agents:home", "catalog:home", "catalog:products", "automation:home", "automation:workflows", "automation:integrations",
            "automation:solutions", "academy:home", "academy:instructors", "solutions:home", "solutions:pricing", "solutions:quote",
            "content:blog", "content:docs",
        ] + [("agents:list", c) for c in ("agents", "copilots", "solutions")]

    def location(self, item):
        if isinstance(item, tuple):
            return reverse(item[0], args=[item[1]])
        return reverse(item)


class Products(_Base):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        from catalog.models import Product

        return Product.objects.public().order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


class Agents(_Base):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        from agents.models import AIAgent

        return AIAgent.objects.filter(status__in=["beta", "live"]).exclude(access="staff").order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


class ServicePackages(_Base):
    priority = 0.8
    changefreq = "monthly"

    def items(self):
        from solutions.models import ServicePackage

        return ServicePackage.objects.filter(is_active=True).order_by("pk")


class BlogPosts(_Base):
    priority = 0.6
    changefreq = "monthly"

    def items(self):
        from content.models import BlogPost

        return BlogPost.objects.published().order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


class DocPages(_Base):
    priority = 0.5
    changefreq = "monthly"

    def items(self):
        from content.models import DocumentationPage

        return DocumentationPage.objects.filter(is_published=True).order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {"pages": StaticPages, "platform": PlatformPages, "courses": Courses, "products": Products, "agents": Agents,
            "services": ServicePackages, "blog": BlogPosts, "docs": DocPages}
