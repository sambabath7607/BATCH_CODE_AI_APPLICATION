"""Notifications push de l'application mobile, via le service Expo (aucune clé requise)."""
import logging
import re
import threading

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
EXPO_URL = "https://exp.host/--/api/v2/push/send"
TOKEN_RE = re.compile(r"^Expo(nent)?PushToken\[[A-Za-z0-9_\-]{10,}\]$")


def valid_token(token):
    return bool(TOKEN_RE.match(token or ""))


def _post(messages):
    from .models import PushToken

    try:
        resp = requests.post(EXPO_URL, json=messages, timeout=5, headers={"Accept": "application/json"})
        tickets = resp.json().get("data", [])
    except (requests.RequestException, ValueError):
        logger.warning("Envoi push impossible", exc_info=True)
        return
    for message, ticket in zip(messages, tickets):
        if ticket.get("status") == "error" and (ticket.get("details") or {}).get("error") == "DeviceNotRegistered":
            PushToken.objects.filter(token=message["to"]).delete()


def send_push(user, title, body="", url=""):
    """Envoie en arrière-plan ; ne bloque jamais la requête et n'échoue jamais."""
    from .models import PushToken

    if not settings.PUSH_ENABLED:
        return 0
    tokens = list(PushToken.objects.filter(user=user).values_list("token", flat=True))
    if not tokens:
        return 0
    messages = [{"to": t, "title": title[:100], "body": body[:200], "sound": "default", "data": {"url": url}} for t in tokens]
    if getattr(settings, "PUSH_SYNC", False):
        _post(messages)
    else:
        threading.Thread(target=_post, args=(messages,), daemon=True).start()
    return len(messages)
