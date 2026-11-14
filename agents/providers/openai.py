"""Fournisseurs OpenAI et « compatible OpenAI » (API /chat/completions), demandés par le cahier des charges
pour ne pas dépendre d'un seul fournisseur. Appels HTTP avec `requests` (aucun paquet en plus).

Ce fichier ne contient aucun appel à Claude : Claude passe par agents/providers/anthropic.py (SDK officiel).
"""
import json

import requests

from .base import BaseProvider, CompletionResult, ProviderError, ProviderNotConfigured

DEFAULT_BASE_URL = "https://api.openai.com/v1"


class OpenAIProvider(BaseProvider):
    kind = "openai"

    def _endpoint(self):
        return (self.provider.base_url or DEFAULT_BASE_URL).rstrip("/") + "/chat/completions"

    def complete(self, request):
        from django.conf import settings

        key = self.provider.api_key()
        if not key:
            raise ProviderNotConfigured(f"Clé absente : définissez {self.provider.api_key_env or 'OPENAI_API_KEY'}.")
        messages = [{"role": "system", "content": request.system}] + [dict(m) for m in request.messages]
        tools = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                   "parameters": t.input_schema or {"type": "object", "properties": {}}}}
                 for t in request.tools]
        result = CompletionResult(text="")
        for _round in range(request.max_tool_rounds + 1):
            body = {"model": request.model_id, "messages": messages, "max_tokens": request.max_tokens}
            if request.temperature is not None:
                body["temperature"] = float(request.temperature)
            if tools:
                body["tools"] = tools
            try:
                response = requests.post(self._endpoint(), json=body, timeout=settings.AI_REQUEST_TIMEOUT,
                                         headers={"Authorization": f"Bearer {key}"})
            except requests.RequestException as exc:
                raise ProviderError("Fournisseur IA injoignable.", retryable=True) from exc
            if response.status_code in (401, 403):
                raise ProviderNotConfigured("Clé refusée par le fournisseur.")
            if response.status_code == 429 or response.status_code >= 500:
                raise ProviderError(f"Fournisseur indisponible ({response.status_code}).", retryable=True)
            if response.status_code >= 400:
                raise ProviderError(f"Requête refusée ({response.status_code}).")
            data = response.json()
            usage = data.get("usage") or {}
            result.input_tokens += usage.get("prompt_tokens", 0)
            result.output_tokens += usage.get("completion_tokens", 0)
            choice = (data.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            result.stop_reason = choice.get("finish_reason") or ""
            calls = message.get("tool_calls") or []
            if not calls or request.run_tool is None:
                result.text = (message.get("content") or "").strip()
                return result
            messages.append({"role": "assistant", "content": message.get("content"), "tool_calls": calls})
            for call in calls:
                fn = call.get("function") or {}
                try:
                    params = json.loads(fn.get("arguments") or "{}")
                    output = request.run_tool(fn.get("name", ""), params)
                except Exception as exc:
                    params, output = {}, f"Erreur de l'outil : {exc}"
                result.tool_calls.append({"name": fn.get("name"), "input": params})
                messages.append({"role": "tool", "tool_call_id": call.get("id"), "content": str(output)[:20_000]})
        result.text = result.text or "La réponse a demandé trop d'étapes. Reformulez votre question."
        return result


class OpenAICompatibleProvider(OpenAIProvider):
    """Tout fournisseur qui expose /chat/completions (Mistral, Groq, OpenRouter, serveur local…) : seule l'adresse change."""

    kind = "openai_compatible"
