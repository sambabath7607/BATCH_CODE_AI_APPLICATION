"""Registre des fournisseurs IA. Ajouter un fournisseur = une classe + une ligne dans PROVIDERS."""
from .anthropic import AnthropicProvider
from .base import CompletionRequest, CompletionResult, ProviderError, ProviderNotConfigured, ToolSpec
from .fake import FakeProvider
from .openai import OpenAICompatibleProvider, OpenAIProvider

PROVIDERS = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "openai_compatible": OpenAICompatibleProvider,
    "fake": FakeProvider,
}


def get_provider(provider):
    """Instance du fournisseur d'un `AIProvider` (modèle Django)."""
    if not provider.is_active:
        raise ProviderNotConfigured(f"Le fournisseur {provider.name} est désactivé.")
    try:
        return PROVIDERS[provider.kind](provider)
    except KeyError as exc:
        raise ProviderNotConfigured(f"Type de fournisseur inconnu : {provider.kind}") from exc


__all__ = ["get_provider", "PROVIDERS", "CompletionRequest", "CompletionResult", "ProviderError", "ProviderNotConfigured", "ToolSpec"]
