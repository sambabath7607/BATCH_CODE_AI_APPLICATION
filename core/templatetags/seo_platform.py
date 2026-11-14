"""Données structurées (JSON-LD schema.org) pour Google : Organization, Product, Course, BlogPosting, FAQ.

Usage dans un gabarit : {% load seo_platform %} puis {% product_jsonld product %}, {% organization_jsonld %}…
Le JSON est produit par json.dumps puis échappé pour être sûr dans une balise <script>.
"""
import json

from django import template
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from core.divisions import BRAND_NAME, all_divisions

register = template.Library()


def _script(data):
    # « < », « > » et « & » deviennent \u003c, \u003e, \u0026 (JSON valide) : impossible de fermer la balise <script>.
    text = (json.dumps(data, ensure_ascii=False)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))
    return format_html('<script type="application/ld+json">{}</script>', mark_safe(text))  # nosec B308 B703


def _abs(path):
    return settings.SITE_URL.rstrip("/") + path if path and path.startswith("/") else path


@register.simple_tag
def organization_jsonld():
    return _script({
        "@context": "https://schema.org", "@type": "Organization", "name": BRAND_NAME, "url": settings.SITE_URL,
        "logo": _abs("/static/img/icon-512.png"), "email": settings.CONTACT_EMAIL,
        "sameAs": [u for u in [getattr(settings, "YOUTUBE_URL", "")] if u],
        "department": [{"@type": "Organization", "name": d.name, "description": str(d.tagline)} for d in all_divisions()],
    })


@register.simple_tag
def product_jsonld(product):
    data = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "name": product.name,
        "description": product.seo_description or product.tagline or product.description[:300],
        "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
        "url": _abs(product.get_absolute_url()),
        "brand": {"@type": "Brand", "name": BRAND_NAME},
    }
    if product.logo:
        data["image"] = _abs(product.logo.url)
    if product.price_from is not None:
        data["offers"] = {"@type": "Offer", "price": str(product.price_from), "priceCurrency": settings.CURRENCY.upper()}
    return _script(data)


@register.simple_tag
def course_jsonld(course):
    return _script({
        "@context": "https://schema.org", "@type": "Course", "name": course.title,
        "description": (course.subtitle or course.description or "")[:300],
        "provider": {"@type": "Organization", "name": BRAND_NAME, "sameAs": settings.SITE_URL},
        "url": _abs(course.get_absolute_url()),
    })


@register.simple_tag
def blogposting_jsonld(post):
    data = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": post.title,
        "description": post.seo_description or post.excerpt, "url": _abs(post.get_absolute_url()),
        "author": {"@type": "Person", "name": str(post.author)} if post.author_id else {"@type": "Organization", "name": BRAND_NAME},
        "publisher": {"@type": "Organization", "name": BRAND_NAME},
    }
    if post.published_at:
        data["datePublished"] = post.published_at.isoformat()
    if post.updated_at:
        data["dateModified"] = post.updated_at.isoformat()
    if post.cover:
        data["image"] = _abs(post.cover.url)
    return _script(data)


@register.simple_tag
def service_jsonld(package):
    return _script({
        "@context": "https://schema.org", "@type": "Service", "name": package.name, "description": package.summary,
        "provider": {"@type": "Organization", "name": BRAND_NAME},
        "offers": {"@type": "Offer", "price": str(package.price), "priceCurrency": settings.CURRENCY.upper()},
    })
