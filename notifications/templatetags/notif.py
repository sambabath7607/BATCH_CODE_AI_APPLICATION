from django import template

from notifications.i18n import localize_url

register = template.Library()
register.filter("localize_url", localize_url)
