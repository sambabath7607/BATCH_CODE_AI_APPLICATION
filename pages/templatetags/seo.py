from django import template
from django.conf import settings
from django.urls import Resolver404, resolve
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe
from django.urls import translate_url

register = template.Library()


@register.simple_tag(takes_context=True)
def language_links(context):
    """Balises canonical et hreflang : une adresse par langue, plus x-default (le français)."""
    request = context.get("request")
    if request is None or request.method != "GET":
        return ""
    try:
        match = resolve(request.path_info)
    except Resolver404:
        return ""
    if match.app_names and match.app_names[0] == "admin":
        return ""
    base = settings.SITE_URL.rstrip("/")
    path = request.path
    rows = []
    for code, _name in settings.LANGUAGES:
        url = translate_url(path, code)
        rows.append((code, base + url))
    current = base + path
    html = format_html('<link rel="canonical" href="{}">\n  ', current)
    html += format_html_join("\n  ", '<link rel="alternate" hreflang="{}" href="{}">', rows)
    default = dict(rows).get(settings.LANGUAGE_CODE)
    if default:
        html += format_html('\n  <link rel="alternate" hreflang="x-default" href="{}">', default)
    return mark_safe(html)


@register.simple_tag
def language_name(code):
    return dict(settings.LANGUAGES).get(code, code)
