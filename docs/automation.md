# Batch Automation — workflows et intégrations

> Section 9 du cahier des charges. Code : `automation/`. Pages : `/automation/`. API : `/api/v1/automation/…`.

## Principe

```
Workflow
  ↓ déclencheur : manuel · planifié (toutes les N minutes) · webhook entrant (signé) · événement de la plateforme
  ↓ étape 1 (action)
  ↓ étape 2 (condition : si fausse → arrêter, ou sauter l'étape suivante)
  ↓ étape 3 (action)
  ↓ action finale
```

Chaque exécution (`AutomationExecution`) garde son statut (en attente, en cours, réussie, échouée, nouvelle tentative prévue,
arrêtée par une condition), les données reçues, les résultats de chaque étape, le nombre de tentatives, l'erreur et un
**journal** ligne par ligne (`ExecutionLog`).

## Actions

| Action | Paramètres (JSON) |
|---|---|
| `send_email` | `to`, `subject`, `body` |
| `http_request` | `url`, `method`, `json` (avec une intégration Webhook ou API) |
| `post_message` | `text` (intégration Slack ou Discord) |
| `api_call` | `method`, `path`, `json` (intégration Google, Microsoft ou CRM) |
| `ai_agent` | `agent` (identifiant), `prompt` → le texte va dans le contexte |
| `set_value` | valeurs à poser dans le contexte |
| `log` | `message` |

Les paramètres acceptent `{{ payload.champ }}`, `{{ steps.1.text }}`, `{{ vars.nom }}`, `{{ workflow.name }}`
(remplacement de texte simple : aucun code n'est exécuté).

## Conditions

Opérateurs : est égal à, est différent de, contient, plus grand que, plus petit que, existe, n'existe pas.

## Erreurs et nouvelles tentatives

Erreur passagère (réseau, 429, 5xx) : nouvelle tentative après 1, 5, 30 puis 120 minutes, jusqu'à `max_retries`.
Erreur définitive (400, adresse refusée…) : échec immédiat. Échec final : notification + courriel au propriétaire.
Tâches Celery : `run_scheduled_workflows` (chaque minute), `retry_failed_executions` (toutes les 5 minutes).

## Intégrations

Abstraction `automation/integrations/base.py`, registre `registry.py` : Courriel, Webhook, API externe (HTTP), Slack,
Discord, Google, Microsoft (Graph), CRM. **Ajouter une intégration** : une classe avec `kind`, `actions` et `execute()`,
une ligne dans `INTEGRATIONS`, et son type dans `Integration.Kind`.

Secrets : intégrations de la plateforme → nom de variable d'environnement ; intégrations des clients → **chiffrés**
(Fernet), jamais réaffichés.

## Sécurité

- Appels sortants : adresses privées, locales et de métadonnées refusées, pas de redirection suivie, délai maximal
  (`automation/integrations/http.py`). Limite connue : un nom de domaine qui change d'adresse entre la vérification et
  l'appel (DNS rebinding) n'est pas bloqué ; pour un risque élevé, placer un proxy de sortie.
- Webhooks entrants : jeton aléatoire + signature `X-Batch-Signature: sha256=<HMAC-SHA256 du corps>` (obligatoire si cochée),
  corps limité à 64 Ko, 60 appels par minute.

## Événements de la plateforme

`billing.order.paid`, `billing.subscription.active`, `solutions.quote.created`, `support.ticket.created`, `accounts.user.signup`.
Les workflows de l'équipe reçoivent tous les événements ; ceux d'un client seulement les siens.
Exemple utile pour les ventes : « Nouvelle demande de devis » → message Slack à l'équipe + courriel de remerciement au client.

## Quotas

Sans abonnement : `AUTOMATION_FREE_RUNS_PER_MONTH` exécutions par mois ; abonnement Automation Pro : quota du plan.
