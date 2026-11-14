"""Registre des intégrations. Ajouter un service : écrire une classe dans base.py (ou un nouveau fichier)
et l'ajouter ici ; ajouter aussi son type à Integration.Kind."""
from .base import (CrmIntegration, DiscordIntegration, EmailIntegration, GoogleIntegration, HttpIntegration, IntegrationError,
                   MicrosoftIntegration, SlackIntegration, WebhookIntegration)

INTEGRATIONS = {cls.kind: cls for cls in (EmailIntegration, WebhookIntegration, HttpIntegration, SlackIntegration,
                                          DiscordIntegration, GoogleIntegration, MicrosoftIntegration, CrmIntegration)}

# Description publique (page /automation/integrations/)
CATALOG = [
    {"kind": "email", "name": "Courriel", "actions": "Envoyer un courriel"},
    {"kind": "webhook", "name": "Webhook", "actions": "Envoyer des données à une adresse"},
    {"kind": "http", "name": "API externe", "actions": "Appeler n'importe quelle API REST"},
    {"kind": "slack", "name": "Slack", "actions": "Publier un message dans un canal"},
    {"kind": "discord", "name": "Discord", "actions": "Publier un message dans un salon"},
    {"kind": "google", "name": "Google", "actions": "Appeler les API Google (Sheets, Drive, Calendar…)"},
    {"kind": "microsoft", "name": "Microsoft", "actions": "Appeler Microsoft Graph (Outlook, Teams, OneDrive…)"},
    {"kind": "crm", "name": "CRM", "actions": "Créer ou mettre à jour des contacts (HubSpot, Pipedrive…)"},
]


def get_integration(integration):
    if integration is None:
        raise IntegrationError("Cette action demande une intégration.", retryable=False)
    if not integration.is_active:
        raise IntegrationError("Intégration désactivée.", retryable=False)
    cls = INTEGRATIONS.get(integration.kind)
    if cls is None:
        raise IntegrationError(f"Type d'intégration inconnu : {integration.kind}", retryable=False)
    return cls(integration)
