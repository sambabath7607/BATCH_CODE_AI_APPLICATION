import json

from django import template
from django.utils.translation import gettext

register = template.Library()

# Textes affichés par l'éditeur de code (clés lues par frontend/codelab.src.js).
MESSAGES = {
    "editor_label": "Éditeur de code",
    "truncated": "… (affichage tronqué)",
    "error_stop": "Le programme s'est arrêté sur une erreur.",
    "expected_ok": "Résultat attendu obtenu. Bravo !",
    "expected_no": "Le résultat ne correspond pas encore à celui demandé.",
    "done": "Terminé.",
    "running": "Exécution…",
    "timeout_out": "Le programme a été arrêté : plus de 10 secondes d'exécution. Boucle infinie ?",
    "timeout_status": "Arrêté : l'exécution était trop longue.",
    "preview_updated": "Aperçu mis à jour.",
    "frame_title": "Exécution du code",
    "preparing": "Préparation…",
    "sqlite_fail": "Impossible de charger SQLite. Vérifiez votre connexion et réessayez.",
    "stopped_out": "Exécution arrêtée.",
    "stopped": "Exécution arrêtée.",
    "refresh_preview": "Actualiser l'aperçu",
    "run": "Exécuter",
    "reset_done": "Code de départ rétabli.",
    "ctx_css": "Page HTML à mettre en forme",
    "ctx_sql": "Base de données de l'exercice (instructions de création)",
    "loading_python": "Chargement de Python (première exécution, quelques secondes)…",
    "loading_sqlite": "Chargement de SQLite…",
    "query_ok": "Requête exécutée (rien à afficher).",
}


@register.simple_tag
def codelab_i18n():
    """JSON des textes de l'éditeur, dans la langue active (attribut data-i18n)."""
    return json.dumps({key: gettext(text) for key, text in MESSAGES.items()}, ensure_ascii=False)
