"""Appels HTTP sortants protégés contre la SSRF : seules les adresses publiques sont autorisées
(pas de localhost, de réseau privé, d'adresse de métadonnées du cloud ni de redirection vers celles-ci)."""
import ipaddress
import socket
from urllib.parse import urlparse

import requests
from django.conf import settings


class UnsafeURL(ValueError):
    pass


def check_url(url):
    """Refuse les schémas autres que http(s) et toute adresse qui résout vers une IP non publique."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise UnsafeURL("Adresse refusée : http(s) seulement.")
    if parts.username or parts.password:
        raise UnsafeURL("Adresse refusée : identifiants dans l'URL.")
    if settings.AUTOMATION_ALLOW_PRIVATE_HOSTS:
        return url
    try:
        infos = socket.getaddrinfo(parts.hostname, parts.port or (443 if parts.scheme == "https" else 80), proto=socket.IPPROTO_TCP)
    except socket.gaierror as exc:
        raise UnsafeURL("Nom de domaine introuvable.") from exc
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global or ip.is_multicast:
            raise UnsafeURL("Adresse refusée : réseau privé ou réservé.")
    return url


def safe_request(method, url, **kwargs):
    """Requête sortante vérifiée, sans suivre les redirections, avec un délai maximal."""
    check_url(url)
    kwargs.setdefault("timeout", settings.AUTOMATION_HTTP_TIMEOUT)
    kwargs["allow_redirects"] = False
    headers = kwargs.pop("headers", {}) or {}
    headers.setdefault("User-Agent", "BatchCodeIA-Automation/1.0")
    response = requests.request(method.upper(), url, headers=headers, **kwargs)
    return response
