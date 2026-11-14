# Rapport de tests

> Phase 14 du cahier des charges (section 19). Commande : `DJANGO_TESTING=1 python manage.py test`
> (sous Windows PowerShell : `$env:DJANGO_TESTING=1; python manage.py test`).

## Résultat du 11 novembre 2026 (copie locale du Bureau)

**537 tests, tous réussis** (`Ran 537 tests … OK`) : les 398 tests existants avant le chantier + 139 nouveaux.

| Domaine demandé (section 19) | Fichier | Tests | Type |
|---|---|---|---|
| Modèles, authentification, rôles, permissions | `tests/test_roles.py` (+ `test_security.py`, `test_flow.py` existants) | 9 | unitaires + intégration |
| Commandes, paiements, abonnements, remboursements, factures, webhooks, tableau des revenus | `tests/test_billing.py` (+ `test_commerce.py`, `test_membership.py`, `test_installments.py` existants) | 29 | unitaires + intégration |
| Formations et progression (Academy) | `tests/test_academy.py` (+ `test_flow.py`, `test_engagement.py` existants) | 7 | intégration |
| Agents IA (fournisseurs Anthropic / OpenAI simulés, accès, limites, coûts, outils) | `tests/test_agents.py` | 16 | unitaires + intégration |
| Workflows (conditions, actions, nouvelles tentatives, SSRF, webhook signé, événements, planification) | `tests/test_automation.py` | 19 | unitaires + intégration |
| API v1 (auth, permissions, pagination, filtres, validation, erreurs, limitation du débit, chaque domaine) | `tests/test_api_v1.py` (+ `test_mobile_api.py` existant) | 17 | API |
| Catalogue, divisions, design system, espaces client, support, administration, tâches de fond | `tests/test_platform_pages.py` | 21 | intégration |

## Ce que les tests garantissent

- Aucun appel réseau réel : Stripe, Anthropic, OpenAI et les intégrations sont simulés (`unittest.mock`) ; le fournisseur IA « factice » sert aux parcours complets.
- Les données d'un compte ne sont jamais visibles par un autre (commandes, factures, conversations, workflows, tickets, API).
- Les webhooks Stripe reçus deux fois ne sont comptés qu'une fois ; une signature invalide est refusée.
- Les tâches planifiées (Celery Beat) pointent toutes vers une tâche qui existe.
- Les textes de l'interface ont leur traduction anglaise (`tests/test_i18n.py`).

## Non couvert par les tests automatiques

- Un vrai paiement Stripe en mode test (à faire à la main avec `stripe listen`, voir `docs/payments.md`).
- Un vrai appel à Claude ou à OpenAI (demande une clé ; voir `docs/ai.md`).
- La construction de l'image Docker (vérifiée pendant l'audit final, voir `docs/rapport_audit.md`).
