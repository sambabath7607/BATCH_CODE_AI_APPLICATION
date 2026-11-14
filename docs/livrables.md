# Livrables (section 31 du cahier des charges)

| N° | Livrable | Où le trouver |
|---|---|---|
| 1 | Arborescence complète | `README.md` → « Arborescence » ; `docs/architecture.md` (applications) |
| 2 | Code fonctionnel | 10 nouvelles applications (`core`, `catalog`, `academy`, `billing`, `solutions`, `agents`, `automation`, `dashboard`, `support`, `content`) + modules existants ; 536 tests réussis |
| 3 | Modèles de base de données | `*/models.py` ; schéma et relations : `docs/database.md` |
| 4 | Migrations | `*/migrations/` (`makemigrations --check` : aucune migration manquante) |
| 5 | API | `api/v1/` (`/api/v1/`) ; `docs/api.md` ; ancienne API mobile conservée (`/api/`) |
| 6 | Authentification | `accounts/` ; 8 rôles + rôles ajoutables ; `docs/authentication.md` |
| 7 | Dashboards | `/dashboard/`, `/client/dashboard/`, `/academy/dashboard/` ; « Revenus et analytics » (`/admin/revenus/`) |
| 8 | Administration | `/admin/` : utilisateurs, rôles, produits, formations, cours, agents, modèles IA, workflows, intégrations, commandes, paiements, abonnements, factures, certificats, blog, documentation, support, notifications, journal d'audit |
| 9 | Système de paiement | `billing/` + `solutions/` (+ `marketplace/` pour les formations) ; `docs/payments.md` |
| 10 | Système de formations | `courses/`, `learning/`, `academy/` ; `docs/academy.md` |
| 11 | Architecture AI | `agents/` (fournisseurs, outils, conversations, consommation) ; `docs/ai.md` |
| 12 | Architecture automation | `automation/` (moteur, intégrations, exécutions) ; `docs/automation.md` |
| 13 | Tests | `tests/` ; `docs/rapport_tests.md` |
| 14 | Docker | `Dockerfile`, `docker-compose.yml`, `docker/entrypoint.sh` (image construite et lancée avec succès) |
| 15 | Variables d'environnement | `.env.example` (aucun vrai secret) |
| 16 | Documentation | `docs/` : architecture, database, authentication, api, ai, automation, academy, payments, deployment, security, + décisions, observabilité, rapports |
| 17 | README | `README.md` |
| 18 | Instructions d'installation | `README.md` → « Installation et lancement local » |
| 19 | Instructions de lancement local | `README.md` (Python ou Docker) |
| 20 | Préparation au déploiement | `docs/deployment.md`, `.github/workflows/ci.yml`, `/health/`, `check --deploy` sans avertissement |

Suivi point par point : `SUIVI.md` · Journal : `JOURNAL.md` · Cahier des charges : `docs/CAHIER_DES_CHARGES.md`.
