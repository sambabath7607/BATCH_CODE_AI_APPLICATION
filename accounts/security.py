"""Sécurité des comptes : limitation des essais, vérification du courriel, double authentification (TOTP)."""
import base64
import hashlib
import hmac
import ipaddress
import secrets
import struct
import time
from datetime import timedelta
from urllib.parse import quote

from django.conf import settings
from django.core import signing
from django.utils.translation import gettext

from notifications.i18n import user_language
from notifications.services import send_localized_mail
from django.urls import reverse
from django.utils import timezone

from .models import LoginFailure

# Valeurs réglables dans .env (voir config/settings.py, « Limites contre les abus »).
MAX_USER_FAILURES = settings.LOGIN_MAX_USER_FAILURES
MAX_IP_FAILURES = settings.LOGIN_MAX_IP_FAILURES
LOCK_MINUTES = settings.LOGIN_LOCK_MINUTES


# ------------------------------------------------------------ essais de connexion

def _keys(username, ip):
    return f"u:{(username or '').strip().lower()[:100]}", f"ip:{ip or '?'}"


def is_locked(username, ip):
    since = timezone.now() - timedelta(minutes=LOCK_MINUTES)
    user_key, ip_key = _keys(username, ip)
    return (
        LoginFailure.objects.filter(key=user_key, created_at__gte=since).count() >= MAX_USER_FAILURES
        or LoginFailure.objects.filter(key=ip_key, created_at__gte=since).count() >= MAX_IP_FAILURES
    )


def record_failure(username, ip):
    for key in _keys(username, ip):
        LoginFailure.objects.create(key=key)
    LoginFailure.objects.filter(created_at__lt=timezone.now() - timedelta(days=1)).delete()


def clear_failures(username):
    LoginFailure.objects.filter(key=_keys(username, None)[0]).delete()


LOCAL_PROXIES = {"", "127.0.0.1", "::1"}  # Nginx sur la même machine (TCP local ou socket Unix)


def client_ip(request):
    """Adresse du visiteur. Derrière Nginx, REMOTE_ADDR vaut 127.0.0.1 pour tout le monde : on lit alors
    X-Real-IP, que Nginx remplace toujours par la vraie adresse. X-Forwarded-For n'est jamais lu (falsifiable)."""
    remote = request.META.get("REMOTE_ADDR") or ""
    if remote in LOCAL_PROXIES:
        try:
            return str(ipaddress.ip_address(request.META.get("HTTP_X_REAL_IP", "").strip()))
        except ValueError:
            pass
    return remote


# ------------------------------------------------------------ limite des demandes

# action : (nombre maximum, fenêtre en minutes). Contre les scripts qui créent des comptes ou envoient des courriels en boucle.
# Les nombres se règlent dans .env (voir config/settings.py, « Limites contre les abus »).
LIMITS = {
    "signup": (settings.SIGNUP_LIMIT_PER_HOUR, 60),
    "reset-ip": (settings.PASSWORD_RESET_LIMIT_PER_HOUR, 60),
    "reset-email": (settings.PASSWORD_RESET_LIMIT_PER_EMAIL, 60),
    "contact": (settings.CONTACT_LIMIT_PER_HOUR, 60),
    "newsletter": (settings.NEWSLETTER_LIMIT_PER_HOUR, 60),
    "verify-email": (settings.VERIFY_EMAIL_LIMIT_PER_HOUR, 60),
    "quote": (getattr(settings, "QUOTE_LIMIT_PER_HOUR", 5), 60),        # demandes de devis par adresse IP
    "ticket": (getattr(settings, "TICKET_LIMIT_PER_HOUR", 10), 60),     # tickets de support par compte
    "ai-message": (getattr(settings, "AI_MESSAGES_PER_MINUTE", 6), 1),  # messages à un agent IA par minute
    "workflow-hook": (getattr(settings, "WORKFLOW_HOOK_LIMIT_PER_MINUTE", 60), 1),  # appels webhook par workflow
}


def too_many_requests_message():
    return gettext("Trop de demandes en peu de temps. Réessayez dans une heure.")


def rate_limited(action, ident):
    """Vrai si `ident` (adresse IP, courriel ou compte) a atteint la limite de `action` ; sinon compte cette demande.
    Les compteurs partagent la table des échecs de connexion (clé + date), vidée après un jour."""
    limit, minutes = LIMITS[action]
    key = f"rl:{action}:{str(ident or '?').strip().lower()[:120]}"
    since = timezone.now() - timedelta(minutes=minutes)
    if LoginFailure.objects.filter(key=key, created_at__gte=since).count() >= limit:
        return True
    LoginFailure.objects.create(key=key)
    LoginFailure.objects.filter(created_at__lt=timezone.now() - timedelta(days=1)).delete()
    return False


# ------------------------------------------------------- vérification du courriel

SALT_VERIFY = "email-verify"


def verification_token(user):
    return signing.dumps({"id": user.pk, "email": user.email}, salt=SALT_VERIFY)


def read_verification_token(token, max_age=3 * 24 * 3600):
    try:
        return signing.loads(token, salt=SALT_VERIFY, max_age=max_age)
    except signing.BadSignature:
        return None


def send_verification_email(user):
    link = settings.SITE_URL + reverse("accounts:verify_email", args=[verification_token(user)])
    send_localized_mail(
        user_language(user), [user.email],
        lambda: gettext("Batch Code IA · confirmez votre courriel"),
        lambda: gettext("Bonjour %(user)s,\n\nConfirmez votre adresse courriel en ouvrant ce lien (valide 3 jours) :\n%(link)s\n") % {"user": user.username, "link": link},
    )


def needs_verification(user):
    return settings.REQUIRE_VERIFIED_EMAIL and user.is_authenticated and not user.email_verified


# ---------------------------------------------------------------- TOTP (RFC 6238)

def new_totp_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _hotp(secret, counter):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8), casefold=True)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = (struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF) % 1_000_000
    return f"{code:06d}"


def totp_counter_match(secret, code, now=None, window=1):
    """Retourne le compteur correspondant au code (±1 pas de 30 s), ou None."""
    code = (code or "").strip().replace(" ", "")
    if len(code) != 6 or not code.isdigit():
        return None
    current = int((now if now is not None else time.time()) // 30)
    for counter in range(current - window, current + window + 1):
        if hmac.compare_digest(_hotp(secret, counter), code):
            return counter
    return None


def verify_totp(user, code, now=None):
    """Vérifie le code et refuse qu'un même code serve deux fois."""
    counter = totp_counter_match(user.totp_secret, code, now)
    if counter is None or counter <= user.totp_last_counter:
        return False
    user.totp_last_counter = counter
    user.save(update_fields=["totp_last_counter"])
    return True


def otpauth_uri(user, secret):
    issuer = settings.COMPANY_NAME
    return f"otpauth://totp/{quote(issuer)}:{quote(user.email)}?secret={secret}&issuer={quote(issuer)}&digits=6&period=30"
