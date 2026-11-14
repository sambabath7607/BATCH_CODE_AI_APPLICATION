"""Outils de gabarit du design system : adresse d'une entrée de menu, icône, page active."""
from django import template
from django.urls import NoReverseMatch, reverse

register = template.Library()


@register.simple_tag
def menu_url(item):
    """Adresse d'une entrée de mega-menu (core.divisions.MenuItem), ou « # » si la page n'existe pas."""
    try:
        return reverse(item.url_name, args=item.args)
    except NoReverseMatch:
        return "#"


@register.simple_tag
def url_or_empty(name, *args):
    """reverse() qui renvoie une chaîne vide au lieu d'une erreur (liens facultatifs)."""
    try:
        return reverse(name, args=args)
    except NoReverseMatch:
        return ""


@register.simple_tag(takes_context=True)
def is_section(context, *prefixes):
    """Vrai si l'adresse actuelle commence par un des préfixes (sans le préfixe de langue /en)."""
    request = context.get("request")
    if request is None:
        return False
    path = request.path
    if path.startswith("/en/"):
        path = path[3:]
    return any(path.startswith(prefix) for prefix in prefixes)


@register.simple_tag
def student_menu():
    """Entrées de la barre latérale de l'espace étudiant (nom d'URL, libellé, icône)."""
    from django.utils.translation import gettext as _

    return [("academy:dashboard", _("Tableau de bord"), "dashboard"), ("learning:my_courses", _("Mes cours"), "book"),
            ("academy:progress", _("Progression"), "progress"), ("academy:projects", _("Projets"), "folder"),
            ("academy:certificates", _("Certificats"), "award"), ("accounts:profile", _("Paramètres"), "settings")]


@register.simple_tag
def account_menu():
    """Entrées de la barre latérale des espaces utilisateur et client ("-" = titre de groupe)."""
    from django.utils.translation import gettext as _

    return [("dashboard:home", _("Vue d'ensemble"), "dashboard"), ("-", _("Facturation"), ""),
            ("dashboard:orders", _("Commandes"), "card"), ("dashboard:subscriptions", _("Abonnements"), "layers"),
            ("dashboard:billing", _("Paiements et factures"), "invoice"), ("-", _("Espace client"), ""),
            ("dashboard:client", _("Tableau de bord client"), "dashboard"), ("dashboard:client_products", _("Mes produits"), "software"),
            ("dashboard:client_invoices", _("Mes factures"), "invoice"), ("support:list", _("Support"), "support"),
            ("-", _("Mes outils"), ""), ("academy:dashboard", _("Espace étudiant"), "academy"), ("agents:home", _("Agents IA"), "agent"),
            ("automation:workflows", _("Automatisations"), "automation"), ("notifications:list", _("Notifications"), "bell"),
            ("accounts:profile", _("Profil"), "user"), ("accounts:security", _("Sécurité"), "shield")]


@register.simple_tag(takes_context=True)
def query_without_page(context):
    """Paramètres de l'adresse actuelle sans « page » (filtres gardés par la pagination), déjà encodés."""
    request = context.get("request")
    if request is None:
        return ""
    params = request.GET.copy()
    params.pop("page", None)
    return params.urlencode()
