# Batch AI — agents IA

> Section 7 du cahier des charges. Code : `agents/`. Pages : `/ai/`. Administration : « Batch AI — agents ».

## Modèle de données

`AIProvider` (fournisseur) → `AIModel` (modèle et coûts) → `AIAgent` (nom, description, prompt système, modèle, outils,
connaissances, configuration, statut, accès) → `AIConversation` → `AIMessage` ; `AIUsage` enregistre chaque appel
(tokens d'entrée et de sortie, coût en $, durée, succès ou erreur).

## Fournisseurs (aucun couplage à un seul)

| Type | Classe | Clé (variable d'environnement) |
|---|---|---|
| Anthropic (Claude) | `agents/providers/anthropic.py` — SDK officiel `anthropic` | `ANTHROPIC_API_KEY` |
| OpenAI | `agents/providers/openai.py` (HTTP) | `OPENAI_API_KEY` |
| Compatible OpenAI (Mistral, OpenRouter, serveur local…) | même fichier, adresse configurable | au choix, ex. `AI_PROVIDER_API_KEY` |
| Factice | `agents/providers/fake.py` | aucune (tests et démonstrations) |

Ajouter un fournisseur : une classe qui hérite de `BaseProvider` et implémente `complete()`, puis une ligne dans
`agents/providers/__init__.py`. La base ne stocke que le **nom** de la variable de la clé.

**Claude** : modèle par défaut `claude-opus-5-5` (choisi agent par agent dans l'administration ; `claude-sonnet-5-5` et
`claude-haiku-5-5` sont créés par `seed_plateforme`). La profondeur de réflexion se règle avec l'**effort** (faible, moyen,
élevé) ; aucun paramètre `temperature` n'est envoyé (refusé par ces modèles). Si le modèle refuse une demande, le repli
automatique côté serveur est activé (`fallbacks: "default"`) et le refus est enregistré.

## Outils

Registre `agents/tools.py` (code exécuté sur nos serveurs, en lecture seule) : date et heure, recherche de formations,
recherche de logiciels, forfaits de services, progression de l'utilisateur. Ajouter un outil : une fonction décorée
`@tool(...)`, puis un « Outil d'agent » dans l'administration, coché sur l'agent. Les résultats d'outils d'un même tour
sont renvoyés ensemble au modèle ; une erreur d'outil est rendue au modèle sans interrompre la réponse.

## Accès, limites, coûts

- Accès : tout compte connecté, abonnés seulement, ou équipe seulement ; statut brouillon / bêta / disponible / archivé.
- Sans abonnement : `AI_FREE_MESSAGES_PER_DAY` messages par jour et par agent (ou la valeur de l'agent).
- Avec abonnement : quota mensuel du plan (`ai_messages_per_month`, vide = illimité).
- Anti-abus : 6 messages par minute et par compte.
- Coûts : `AIModel` connaît les prix par million de tokens ; chaque appel enregistre son coût. Le total des 30 derniers jours
  est sur le tableau « Revenus et analytics ».

## Sécurité

Prompt système commun : les connaissances sont placées entre balises `<connaissances>` et traitées comme des données.
Conversations visibles seulement par leur auteur. Réponses affichées en texte (pas de HTML).

## Traitement en tâche de fond

`agents.tasks.generate_reply_task` (Celery) : la page n'attend pas le modèle quand Redis est configuré ; deux nouvelles
tentatives en cas d'erreur passagère (réseau, surcharge). Sans Redis, la réponse est calculée tout de suite.

## Essayer en local sans clé

```bash
python manage.py seed_plateforme --demo
```
