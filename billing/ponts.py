"""Pont signé vers le service YouTube Uploader (api.batchcodeia.com).

Quand un abonnement au produit `youtube-uploader` devient actif, change ou se termine, le site prévient le service :
offre « pro » (paiement actif ou en essai) ou « gratuit » (annulé, impayé, fin de période).

- Corps JSON signé HMAC-SHA256 (« <horodatage>.<corps> », secret PONT_SECRET partagé), refusé par le service après 5 min.
- Le compte du service est retrouvé par la référence « user-<id> » (stable), sinon par le **même courriel** ;
  courriel inconnu → le service crée le compte et envoie « Choisis ton mot de passe ».
- 1er essai tout de suite (5 s au plus) ; en cas d'échec, nouveaux essais en tâche de fond (Celery), puis
  rattrapage quotidien (`sync_youtube_bridges`, commande `rattrapage_youtube_uploader`).
- Chaque essai recalcule l'état du moment : un vieil état n'est jamais renvoyé.
"""
import hashlib
import hmac
import json
import logging
import time
import uuid

import requests
from django.conf import settings
from django.utils import timezone

from .models import Subscription, YoutubeBridge

logger = logging.getLogger(__name__)
RETRY_DELAYS = [60, 300, 900, 3600, 6 * 3600]   # secondes avant chaque nouvel essai en tâche de fond


class BridgeError(Exception):
    pass


def is_youtube_plan(plan):
    return bool(plan and plan.product_id and plan.product.slug == settings.YOUTUBE_UPLOADER_SLUG)


def youtube_subscriptions(user):
    return Subscription.objects.filter(user=user, plan__product__slug=settings.YOUTUBE_UPLOADER_SLUG).order_by("-started_at")


def youtube_state(user):
    """État à transmettre : Pro si au moins un abonnement YouTube Uploader est actif ou en essai."""
    subs = list(youtube_subscriptions(user).select_related("plan"))
    active = next((s for s in subs if s.is_active), None)
    if active:
        return {"offre": "pro", "statut": active.status, "fin_periode": active.current_period_end}
    return {"offre": "gratuit", "statut": subs[0].status if subs else "none", "fin_periode": None}


def sign(secret, timestamp, body):
    return hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


def send(user):
    """Envoie l'état actuel au service. Renvoie la réponse JSON du service ; lève BridgeError en cas d'échec."""
    bridge, _ = YoutubeBridge.objects.get_or_create(user=user)
    state = youtube_state(user)
    bridge.offer, bridge.email, bridge.period_end = state["offre"], user.email, state["fin_periode"]
    bridge.attempts += 1
    bridge.sent_at = timezone.now()
    try:
        if not settings.PONT_SECRET:
            raise BridgeError("PONT_SECRET absent du .env : pont non configuré")
        if not user.email:
            raise BridgeError("compte sans courriel")
        payload = {"evenement": uuid.uuid4().hex, "email": user.email, "offre": state["offre"], "statut": state["statut"],
                   "reference": f"user-{user.pk}",
                   "fin_periode": state["fin_periode"].isoformat() if state["fin_periode"] else None,
                   "etat_le": timezone.now().isoformat()}
        body = json.dumps(payload, separators=(",", ":")).encode()
        timestamp = str(int(time.time()))
        try:
            response = requests.post(settings.PONT_URL, data=body, timeout=settings.PONT_TIMEOUT, headers={
                "Content-Type": "application/json", "X-Pont-Horodatage": timestamp,
                "X-Pont-Signature": sign(settings.PONT_SECRET, timestamp, body)})
        except requests.RequestException as exc:
            raise BridgeError(f"service injoignable ({exc.__class__.__name__})") from exc
        if response.status_code != 200:
            raise BridgeError(f"réponse {response.status_code} du service")
        try:
            result = response.json()
        except ValueError:
            result = {}
    except BridgeError as exc:
        bridge.delivered, bridge.last_error = False, str(exc)[:255]
        bridge.save()
        raise
    bridge.delivered, bridge.delivered_at, bridge.last_error = True, timezone.now(), ""
    if result.get("compte_cree"):
        bridge.account_created = True
    bridge.save()
    return result


def needs_sending(user):
    """Faut-il prévenir le service ? Oui si l'état a changé depuis le dernier envoi réussi (ou s'il a échoué)."""
    bridge = YoutubeBridge.objects.filter(user=user).first()
    if bridge is None:
        return youtube_subscriptions(user).exists()
    state = youtube_state(user)
    return not bridge.delivered or bridge.offer != state["offre"] or bridge.period_end != state["fin_periode"]


def notify_bridge(user, force=False):
    """Appelé après chaque changement d'un abonnement YouTube Uploader. Ne lève jamais d'erreur (le paiement reste valide)."""
    try:
        if not force and not needs_sending(user):
            return None
        return send(user)
    except BridgeError as exc:
        logger.warning("Pont YouTube Uploader : échec pour le compte %s (%s), nouvel essai planifié", user.pk, exc)
        schedule_retry(user.pk, 0)
    except Exception:
        logger.exception("Pont YouTube Uploader : erreur inattendue pour le compte %s", user.pk)
    return None


def schedule_retry(user_id, attempt):
    if attempt >= len(RETRY_DELAYS):
        logger.error("Pont YouTube Uploader : abandon pour le compte %s, le rattrapage quotidien réessaiera", user_id)
        return
    if settings.CELERY_TASK_ALWAYS_EAGER:
        # Sans Redis, une tâche « plus tard » s'exécuterait tout de suite et bloquerait la page : on laisse le rattrapage quotidien
        logger.warning("Pont YouTube Uploader : pas de tâche de fond (sans Redis) ; rattrapage quotidien pour le compte %s", user_id)
        return
    from .tasks import retry_youtube_bridge

    try:
        retry_youtube_bridge.apply_async((user_id, attempt + 1), countdown=RETRY_DELAYS[attempt])
    except Exception:
        logger.exception("Pont YouTube Uploader : nouvel essai impossible à planifier (compte %s)", user_id)


def sync_all():
    """Rattrapage : renvoie l'état de chaque client YouTube Uploader (abonnés, anciens abonnés, envois en échec)."""
    from django.db.models import Q

    from accounts.models import User

    users = User.objects.filter(Q(subscriptions__plan__product__slug=settings.YOUTUBE_UPLOADER_SLUG)
                                | Q(youtube_bridge__isnull=False)).distinct()
    sent = failed = 0
    for user in users.iterator():
        try:
            send(user)
            sent += 1
        except BridgeError:
            failed += 1
    return {"envoyes": sent, "echecs": failed}
