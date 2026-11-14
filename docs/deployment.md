# Déploiement

> Sections 23, 24 et 25 du cahier des charges. Rien ici n'a été exécuté sur le serveur de production :
> ce guide prépare la mise en ligne, que le propriétaire décide et lance lui-même.

## Les trois environnements

| | development | staging | production |
|---|---|---|---|
| `DJANGO_ENV` | `development` (défaut) | `staging` | `production` |
| `DJANGO_DEBUG` | 1 | 0 | 0 |
| Base de données | SQLite (ou PostgreSQL via Docker) | PostgreSQL | PostgreSQL |
| Redis / Celery | facultatif (tâches exécutées tout de suite) | conseillé | conseillé |
| Stripe | mode test | mode test | mode réel |
| `REQUIRE_STAFF_2FA` | 0 | 1 | 1 |

En staging et en production, le site refuse de démarrer sans `DJANGO_SECRET_KEY`.

## Option A — serveur actuel (systemd + Nginx + Gunicorn)

Méthode déjà en place sur le serveur (voir `deploy/DEPLOIEMENT.md`). Pour cette version :

1. Sauvegarder la base et les fichiers (`python manage.py backup_site`).
2. Récupérer le code, puis installer les nouvelles dépendances : `pip install -r requirements.txt` (ajout de `celery` et `redis`).
3. Appliquer les migrations : `python manage.py migrate` (nouvelles tables seulement ; aucune table existante supprimée).
4. `python manage.py collectstatic --noinput` puis `python tools/compile_messages.py`.
5. Contenu de départ (facultatif) : `python manage.py seed_plateforme`, puis **valider les prix** dans l'administration.
6. Redémarrer le service du site.
7. Stripe → Webhooks : ajouter les événements listés dans `docs/payments.md` (même adresse `/paiement/webhook/`).
8. Tâches planifiées, au choix :
   - **sans Redis** (serveur de 512 Mo) : garder les tâches cron existantes et ajouter, toutes les minutes,
     `python manage.py shell -c "from automation.tasks import run_scheduled_workflows, retry_failed_executions; run_scheduled_workflows(); retry_failed_executions()"` ;
   - **avec Redis** (serveur d'au moins 2 Go) : deux services systemd de plus, `celery -A config worker -l info` et
     `celery -A config beat -l info`, et `REDIS_URL=redis://localhost:6379/0` dans `.env`.

## Option B — Docker (serveur plus grand ou nouvel hébergement)

```bash
cp .env.example .env              # puis renseigner les vraies valeurs
docker compose up -d --build      # web (migrations automatiques), db (PostgreSQL 16), redis, worker, beat
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_plateforme
```

Le conteneur tourne sans privilèges (utilisateur `app`), vérifie sa santé sur `/health/` et attend la base au démarrage.
En production, placer Nginx (ou Traefik) devant le port 8000 pour le HTTPS, et remplacer les mots de passe de
développement de `docker-compose.yml` par des variables de `.env`.

## CI/CD (GitHub Actions)

`.github/workflows/ci.yml` : tests (PostgreSQL + Redis) → lint (ruff) → sécurité (bandit, pip-audit, `check --deploy`)
→ construction de l'image Docker → déploiement. Le déploiement ne s'exécute que sur `main`, à la main
(« Run workflow ») et seulement si les secrets GitHub `DEPLOY_HOST`, `DEPLOY_USER` et `DEPLOY_SSH_KEY` existent :
aucun identifiant n'est écrit dans le dépôt.

## Vérifications après déploiement

- `https://votre-domaine/health/` répond `{"status": "ok", …}`.
- `python manage.py check --deploy` sans avertissement.
- Un paiement en mode test de bout en bout (forfait + abonnement), puis un remboursement.
- Le tableau « Revenus et analytics » affiche le paiement.
