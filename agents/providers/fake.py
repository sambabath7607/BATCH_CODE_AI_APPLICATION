"""Fournisseur factice : répond sans appel réseau (tests, développement sans clé, démonstrations).

Si le message contient « outil:<nom> », il appelle cet outil une fois pour tester la boucle d'outils.
"""
import re

from .base import BaseProvider, CompletionResult


class FakeProvider(BaseProvider):
    kind = "fake"

    def complete(self, request):
        last = next((m["content"] for m in reversed(request.messages) if m["role"] == "user"), "")
        result = CompletionResult(text="", stop_reason="end_turn",
                                  input_tokens=sum(len(str(m["content"]).split()) for m in request.messages) + len(request.system.split()))
        match = re.search(r"outil:([a-z_]+)", str(last))
        tool_output = ""
        if match and request.run_tool:
            name = match.group(1)
            result.tool_calls.append({"name": name, "input": {}})
            try:
                tool_output = f" Résultat de l'outil {name} : {request.run_tool(name, {})}"
            except Exception as exc:
                tool_output = f" Erreur de l'outil {name} : {exc}"
        result.text = f"[Réponse de démonstration] Vous avez écrit : « {str(last)[:200]} ».{tool_output}"
        result.output_tokens = len(result.text.split())
        return result
