"""Abstraction des intégrations : chaque service (courriel, webhook, Slack, Discord, Google, Microsoft, CRM, API)
est une classe qui sait exécuter des actions. Ajouter un service = une classe + `@register("type")`."""
from django.conf import settings
from django.core.mail import send_mail

from .http import safe_request


class IntegrationError(Exception):
    """Échec d'une intégration. `retryable` : une nouvelle tentative peut réussir (réseau, 5xx, 429)."""

    def __init__(self, message, retryable=True):
        super().__init__(message)
        self.retryable = retryable


class BaseIntegration:
    kind = ""
    actions = ()  # actions prises en charge

    def __init__(self, integration):
        self.integration = integration  # automation.models.Integration (ou None pour les actions sans service)
        self.config = integration.config if integration else {}

    def secret(self):
        return self.integration.get_secret() if self.integration else ""

    def execute(self, action, params):  # pragma: no cover - interface
        raise NotImplementedError

    @staticmethod
    def _check(response):
        if response.status_code == 429 or response.status_code >= 500:
            raise IntegrationError(f"Service indisponible ({response.status_code}).", retryable=True)
        if response.status_code >= 400:
            raise IntegrationError(f"Requête refusée ({response.status_code}).", retryable=False)
        try:
            return {"status": response.status_code, "body": response.json()}
        except ValueError:
            return {"status": response.status_code, "body": response.text[:2000]}


class EmailIntegration(BaseIntegration):
    kind = "email"
    actions = ("send_email",)

    def execute(self, action, params):
        to = params.get("to") or self.config.get("to")
        if not to:
            raise IntegrationError("Destinataire manquant.", retryable=False)
        recipients = [to] if isinstance(to, str) else list(to)
        send_mail(str(params.get("subject", "Batch Code IA"))[:200], str(params.get("body", "")),
                  settings.DEFAULT_FROM_EMAIL, recipients[:20], fail_silently=False)
        return {"sent_to": recipients[:20]}


class WebhookIntegration(BaseIntegration):
    """Envoie un JSON vers une adresse (POST par défaut). L'URL vient des réglages, ou du secret si elle est confidentielle."""

    kind = "webhook"
    actions = ("http_request",)

    def execute(self, action, params):
        url = params.get("url") or self.config.get("url") or self.secret()
        method = (params.get("method") or self.config.get("method") or "POST").upper()
        if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
            raise IntegrationError("Méthode HTTP non autorisée.", retryable=False)
        headers = dict(self.config.get("headers") or {})
        if self.config.get("auth") == "bearer" and self.secret():
            headers["Authorization"] = f"Bearer {self.secret()}"
        body = params.get("json", params.get("body"))
        response = safe_request(method, url, json=body if method != "GET" else None, headers=headers,
                                params=params.get("query") if method == "GET" else None)
        return self._check(response)


class HttpIntegration(WebhookIntegration):
    kind = "http"


class SlackIntegration(BaseIntegration):
    """Webhook entrant Slack : l'URL (secrète) est dans le secret de l'intégration."""

    kind = "slack"
    actions = ("post_message",)

    def execute(self, action, params):
        url = self.secret() or self.config.get("url")
        return self._check(safe_request("POST", url, json={"text": str(params.get("text", ""))[:3000]}))


class DiscordIntegration(SlackIntegration):
    kind = "discord"

    def execute(self, action, params):
        url = self.secret() or self.config.get("url")
        return self._check(safe_request("POST", url, json={"content": str(params.get("text", ""))[:2000]}))


class BearerApiIntegration(BaseIntegration):
    """API REST avec jeton (Google, Microsoft Graph, CRM…) : `api_call` vers base_url + chemin.
    Le jeton d'accès (OAuth) est le secret de l'intégration ; il n'est jamais écrit dans le workflow."""

    default_base_url = ""
    actions = ("api_call",)

    def execute(self, action, params):
        base = (self.config.get("base_url") or self.default_base_url).rstrip("/")
        path = "/" + str(params.get("path", "")).lstrip("/")
        if not base:
            raise IntegrationError("Adresse de l'API manquante (réglage base_url).", retryable=False)
        method = (params.get("method") or "GET").upper()
        headers = {"Authorization": f"Bearer {self.secret()}"} if self.secret() else {}
        response = safe_request(method, base + path, headers=headers, json=params.get("json") if method != "GET" else None,
                                params=params.get("query") if method == "GET" else None)
        return self._check(response)


class GoogleIntegration(BearerApiIntegration):
    kind = "google"
    default_base_url = "https://www.googleapis.com"


class MicrosoftIntegration(BearerApiIntegration):
    kind = "microsoft"
    default_base_url = "https://graph.microsoft.com/v1.0"


class CrmIntegration(BearerApiIntegration):
    """CRM au choix (HubSpot, Pipedrive, Zoho…) : base_url dans les réglages."""

    kind = "crm"
