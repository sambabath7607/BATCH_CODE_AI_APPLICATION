# Observabilité : journaux, erreurs, métriques, santé

> Section 21 du cahier des charges.

| Besoin | Ce qui existe | Où |
|---|---|---|
| **Logging** | Journaux en console (lus par `journalctl` ou `docker logs`), niveau `LOG_LEVEL`, identifiant de requête sur chaque ligne et dans l'en-tête `X-Request-ID` | `config/settings.py` (`LOGGING`), `core/middleware.py` |
| **Erreurs** | Chaque erreur 500 est journalisée **et envoyée par courriel** aux adresses `ADMINS` (sans le contenu de la requête) ; les erreurs IA, d'automatisation et de paiement ont leur propre trace (`AIUsage`, `ExecutionLog`, journal du webhook) | `config/settings.py`, `agents/`, `automation/` |
| **Audit logs** | `core.AuditLog` : actions sensibles + toutes les actions de l'administration, en lecture seule | `core/models.py`, `core/apps.py` |
| **Métriques** | `/metrics/` au format Prometheus : requêtes, erreurs 4xx/5xx, durée cumulée, revenus du mois, objectif, MRR, abonnements, devis, tickets, appels et coûts IA, exécutions d'automatisation par statut | `core/metrics.py` |
| **Monitoring** | `/health/` et `/api/health/` : 200 si la base et le cache répondent, 503 sinon ; utilisé par le `HEALTHCHECK` Docker | `core/metrics.py`, `Dockerfile` |
| **Tableau métier** | Administration → « Revenus et analytics » | `billing/admin_views.py` |

## Brancher une surveillance externe

1. **Disponibilité** : un service de surveillance (ex. UptimeRobot, offre gratuite à vérifier) interroge
   `https://votre-domaine/health/` toutes les 5 minutes et alerte si la réponse n'est pas 200.
2. **Métriques** : définir `METRICS_TOKEN` dans `.env`, puis configurer Prometheus ou Grafana Cloud avec
   `Authorization: Bearer <METRICS_TOKEN>` sur `https://votre-domaine/metrics/`.
3. **Erreurs** : renseigner `ADMINS=Votre nom:vous@domaine.com` et un serveur SMTP (`EMAIL_*`). Pour un suivi plus riche
   (regroupement des erreurs, traces), un service comme Sentry peut être ajouté plus tard : c'est un paquet de plus et un
   service externe, à décider par le propriétaire.

Les compteurs de requêtes sont gardés dans le cache : avec Redis ils sont communs à tous les processus ; sans Redis
(cache en mémoire), ils sont propres à chaque processus et repartent de zéro au redémarrage.
