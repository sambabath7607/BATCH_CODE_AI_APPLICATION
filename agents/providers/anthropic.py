"""Fournisseur Anthropic (Claude), avec le SDK officiel `anthropic`.

- Modèle par défaut des agents : claude-opus-5-5 (choisi dans l'administration, modèle par modèle).
- Pas de paramètre `thinking` : les modèles Claude récents réfléchissent de façon adaptative par défaut ;
  la profondeur se règle avec `output_config.effort` (low / medium / high).
- Pas de `temperature` : refusée par les modèles Claude récents.
- Repli automatique si le modèle refuse une demande (bêta « server-side-fallback », fallbacks="default").
- Boucle d'outils : la réponse complète (y compris les blocs de réflexion) est renvoyée telle quelle au tour suivant,
  et tous les résultats d'outils d'un tour partent dans UN seul message.
"""
import json

import anthropic

from .base import BaseProvider, CompletionResult, ProviderError, ProviderNotConfigured

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicProvider(BaseProvider):
    kind = "anthropic"

    def _client(self, timeout):
        key = self.provider.api_key()
        if not key:
            raise ProviderNotConfigured(f"Clé absente : définissez {self.provider.api_key_env or 'ANTHROPIC_API_KEY'}.")
        return anthropic.Anthropic(api_key=key, timeout=timeout, max_retries=2)

    def complete(self, request):
        from django.conf import settings

        client = self._client(settings.AI_REQUEST_TIMEOUT)
        tools = [{"name": t.name, "description": t.description, "input_schema": t.input_schema or {"type": "object", "properties": {}}}
                 for t in request.tools]
        messages = [{"role": m["role"], "content": m["content"]} for m in request.messages]
        result = CompletionResult(text="")
        for _round in range(request.max_tool_rounds + 1):
            kwargs = {
                "model": request.model_id, "max_tokens": request.max_tokens, "system": request.system, "messages": messages,
                "output_config": {"effort": request.effort}, "betas": [FALLBACK_BETA], "extra_body": {"fallbacks": "default"},
            }
            if tools:
                kwargs["tools"] = tools
            try:
                response = client.beta.messages.create(**kwargs)
            except anthropic.AuthenticationError as exc:
                raise ProviderNotConfigured("Clé Anthropic refusée.") from exc
            except anthropic.BadRequestError as exc:
                raise ProviderError(f"Requête refusée par Anthropic : {exc.message}") from exc
            except anthropic.RateLimitError as exc:
                raise ProviderError("Trop de demandes pour le moment.", retryable=True) from exc
            except anthropic.APIStatusError as exc:
                raise ProviderError(f"Erreur Anthropic ({exc.status_code}).", retryable=exc.status_code >= 500) from exc
            except anthropic.APIConnectionError as exc:
                raise ProviderError("Anthropic injoignable.", retryable=True) from exc

            result.input_tokens += response.usage.input_tokens or 0
            result.output_tokens += response.usage.output_tokens or 0
            result.stop_reason = response.stop_reason or ""
            if response.stop_reason == "refusal":
                result.refused = True
                result.text = "Je ne peux pas répondre à cette demande."
                return result
            text = "".join(block.text for block in response.content if block.type == "text").strip()
            tool_uses = [block for block in response.content if block.type == "tool_use"]
            if response.stop_reason != "tool_use" or not tool_uses or request.run_tool is None:
                result.text = text
                return result
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in tool_uses:
                params = block.input if isinstance(block.input, dict) else json.loads(block.input or "{}")
                result.tool_calls.append({"name": block.name, "input": params})
                try:
                    output, is_error = request.run_tool(block.name, params), False
                except Exception as exc:  # l'erreur d'un outil est rendue au modèle, sans arrêter la réponse
                    output, is_error = f"Erreur de l'outil : {exc}", True
                tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(output)[:20_000],
                                     "is_error": is_error})
            messages.append({"role": "user", "content": tool_results})
        result.text = result.text or "La réponse a demandé trop d'étapes. Reformulez votre question."
        return result
