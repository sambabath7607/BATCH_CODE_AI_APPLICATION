"""Abstraction des fournisseurs de modèles IA.

Chaque fournisseur reçoit la même requête (`CompletionRequest`) et rend la même réponse (`CompletionResult`).
La boucle d'appel d'outils est propre à chaque fournisseur (formats différents) mais l'exécution des outils
passe toujours par `request.run_tool(nom, paramètres)` (registre agents/tools.py), côté serveur.
"""
from dataclasses import dataclass, field
from typing import Callable


class ProviderError(Exception):
    """Erreur du fournisseur (réseau, quota, refus). `retryable` : une nouvelle tentative peut réussir."""

    def __init__(self, message, retryable=False):
        super().__init__(message)
        self.retryable = retryable


class ProviderNotConfigured(ProviderError):
    """Clé d'API absente ou fournisseur inactif."""


@dataclass
class ToolSpec:
    name: str
    description: str
    input_schema: dict


@dataclass
class CompletionRequest:
    model_id: str
    system: str
    messages: list                      # [{"role": "user" | "assistant", "content": "texte"}, ...]
    max_tokens: int = 8000
    effort: str = "medium"
    temperature: float | None = None
    tools: list = field(default_factory=list)       # [ToolSpec]
    run_tool: Callable | None = None                # (nom, dict) -> str
    max_tool_rounds: int = 5


@dataclass
class CompletionResult:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    stop_reason: str = ""
    tool_calls: list = field(default_factory=list)  # [{"name": ..., "input": ...}]
    refused: bool = False


class BaseProvider:
    kind = ""

    def __init__(self, provider):
        self.provider = provider  # agents.models.AIProvider

    def complete(self, request: CompletionRequest) -> CompletionResult:  # pragma: no cover - interface
        raise NotImplementedError
