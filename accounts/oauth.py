"""Connexion avec Google ou GitHub (OAuth 2.0 / OpenID Connect, code d'autorisation + PKCE).

Sécurité : paramètre `state` lié à la session, PKCE, courriel du fournisseur exigé **vérifié**, aucune liaison
automatique à un compte existant (il faut d'abord s'y connecter), jamais de rôle autre qu'étudiant à la création.
"""
import base64
import hashlib
import re
import secrets
from urllib.parse import urlencode

import requests
from django.conf import settings

TIMEOUT = 10

PROVIDERS = {
    "google": {
        "label": "Google",
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scope": "openid email profile",
    },
    "github": {
        "label": "GitHub",
        "authorize": "https://github.com/login/oauth/authorize",
        "token": "https://github.com/login/oauth/access_token",
        "scope": "read:user user:email",
    },
}


class OAuthError(Exception):
    """Message destiné à l'utilisateur."""


def credentials(provider):
    return getattr(settings, f"{provider.upper()}_CLIENT_ID", ""), getattr(settings, f"{provider.upper()}_CLIENT_SECRET", "")


def enabled_providers():
    return [(key, cfg["label"]) for key, cfg in PROVIDERS.items() if all(credentials(key))]


def redirect_uri(provider):
    return f"{settings.SITE_URL}/compte/social/{provider}/retour/"


def new_flow():
    """(state, verifier, challenge)"""
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return secrets.token_urlsafe(24), verifier, challenge


def authorize_url(provider, state, challenge):
    client_id, _ = credentials(provider)
    params = {"client_id": client_id, "redirect_uri": redirect_uri(provider), "state": state,
              "scope": PROVIDERS[provider]["scope"]}
    if provider == "google":
        params.update(response_type="code", code_challenge=challenge, code_challenge_method="S256", prompt="select_account")
    else:
        params.update(code_challenge=challenge, code_challenge_method="S256")
    return f"{PROVIDERS[provider]['authorize']}?{urlencode(params)}"


def _exchange(provider, code, verifier):
    client_id, secret = credentials(provider)
    try:
        resp = requests.post(
            PROVIDERS[provider]["token"], timeout=TIMEOUT, headers={"Accept": "application/json"},
            data={"client_id": client_id, "client_secret": secret, "code": code, "code_verifier": verifier,
                  "redirect_uri": redirect_uri(provider), "grant_type": "authorization_code"},
        )
        token = resp.json().get("access_token")
    except (requests.RequestException, ValueError) as exc:
        raise OAuthError("Le service de connexion ne répond pas. Réessayez.") from exc
    if not token:
        raise OAuthError("La connexion a été refusée par le fournisseur.")
    return token


def fetch_profile(provider, code, verifier):
    """Retourne {uid, email, name} avec un courriel vérifié, ou lève OAuthError."""
    token = _exchange(provider, code, verifier)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    try:
        if provider == "google":
            data = requests.get("https://openidconnect.googleapis.com/v1/userinfo", headers=headers, timeout=TIMEOUT).json()
            email, verified, uid, name = data.get("email"), data.get("email_verified"), data.get("sub"), data.get("name", "")
        else:
            data = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT).json()
            uid, name = data.get("id"), data.get("name") or data.get("login", "")
            email, verified = None, False
            for entry in requests.get("https://api.github.com/user/emails", headers=headers, timeout=TIMEOUT).json():
                if entry.get("primary") and entry.get("verified"):
                    email, verified = entry.get("email"), True
                    break
    except (requests.RequestException, ValueError, AttributeError, TypeError) as exc:
        raise OAuthError("Impossible de lire votre profil chez le fournisseur.") from exc
    if not uid or not email or verified is not True:
        raise OAuthError("Votre courriel n'est pas vérifié chez le fournisseur : confirmez-le là-bas, puis réessayez.")
    return {"uid": str(uid), "email": email.lower(), "name": name}


def unique_username(User, email):
    base = re.sub(r"[^a-z0-9_]", "", email.split("@")[0].lower())[:20] or "membre"
    name, n = base, 1
    while User.objects.filter(username__iexact=name).exists():
        n += 1
        name = f"{base}{n}"
    return name
