# API REST v1

> Section 14 du cahier des charges. Code : `api/v1/`. Racine : `GET /api/v1/` (liste des adresses).
> L'ancienne API `/api/…` reste en place pour l'application mobile, avec son format habituel.

## Authentification

```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ -H "Content-Type: application/json" \
     -d '{"username": "vous", "password": "…", "code": "123456"}'      # « code » seulement si la 2FA est activée
# → {"token": "…", "user": {…}}
curl http://localhost:8000/api/v1/users/me/ -H "Authorization: Bearer <jeton>"
```

La session du site fonctionne aussi (navigateur connecté). `POST /api/v1/auth/logout/` supprime le jeton.

## Adresses par domaine

| Domaine | Adresse | Méthodes | Accès |
|---|---|---|---|
| auth | `auth/login/`, `auth/register/`, `auth/logout/` | POST | public / connecté |
| users | `users/me/` | GET, PATCH (nom, prénom) | connecté |
| users | `users/?q=&role=` | GET | équipe |
| products | `products/?division=&type=&category=&q=`, `products/<slug>/`, `products/<slug>/plans/` | GET | public |
| courses | `courses/?q=&category=&level=&free=1`, `courses/<slug>/` | GET | public |
| orders | `orders/?status=` | GET | ses commandes |
| payments | `payments/?kind=`, `invoices/` | GET | ses paiements et factures |
| subscriptions | `plans/?division=` (public), `subscriptions/`, `subscriptions/checkout/` {"plan"}, `subscriptions/<id>/cancel/`, `…/resume/` | GET, POST | connecté |
| agents | `agents/?category=`, `agents/<slug>/`, `agents/<slug>/conversations/` {"content"} | GET, POST | public / connecté |
| agents | `conversations/`, `conversations/<id>/messages/` (GET, POST {"content"}), DELETE `conversations/<id>/` | | ses conversations |
| automation | `automation/workflows/` (CRUD), `automation/workflows/<id>/run/` {"payload"}, `automation/executions/?workflow=&status=`, `automation/integrations/` | | ses workflows |
| notifications | `notifications/?unread=1`, `notifications/<id>/read/`, `notifications/read-all/` | GET, POST | les siennes |

## Règles communes

- **Pagination** : `?page=2&page_size=50` (100 au plus) → `{"count", "next", "previous", "results"}`.
- **Validation** : sérialiseurs DRF ; une donnée invalide renvoie 400 avec le détail par champ.
- **Erreurs** (toujours la même forme) :
  ```json
  {"error": {"code": "validation_error", "message": "Certaines données sont invalides.", "details": {"email": ["…"]}}}
  ```
  Codes : `validation_error` (400), `not_authenticated` (401), `permission_denied` (403), `not_found` (404), `conflict` (409),
  `throttled` / `rate_limited` (429), `service_unavailable` (503).
- **Limitation du débit** : 120 requêtes/min sans compte, 600/min avec compte, 20/min pour la connexion et l'inscription
  (`API_THROTTLE_ANON`, `API_THROTTLE_USER`, `API_THROTTLE_AUTH`).
- **Versionnement** : la version est dans l'adresse (`/api/v1/`). Une v2 pourra coexister sans casser les clients de la v1.
- **Réponse d'un agent** : `POST …/messages/` renvoie le message de l'agent ; s'il est `"pending"` (Redis configuré),
  relire `GET conversations/<id>/messages/` jusqu'à `"done"`.

## Santé

`GET /api/health/` (voir `docs/observability.md`).
