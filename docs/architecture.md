# Architecture de la plateforme BATCH CODE IA

> Phase 1 du cahier des charges ([CAHIER_DES_CHARGES.md](CAHIER_DES_CHARGES.md), sections 1, 2, 18, 27 et 30).
> Décisions détaillées : [decisions.md](decisions.md) · Base de données : [database.md](database.md).

## 1. Analyse des besoins et de l'existant

**Ce qui existe déjà (novembre 2026) :** une plateforme Django 5.2 de formation en ligne, en production sur batchcodeia.com.

| Domaine | Application | Déjà fait |
|---|---|---|
| Comptes | `accounts` | Inscription, connexion, courriel de vérification, mot de passe oublié, 2FA (TOTP), Google/GitHub, limitation des essais, rôles étudiant / professeur / administrateur |
| Formations | `courses` | Catégories, cours, modules, leçons (texte, vidéo, PDF, quiz, exercice de code), ressources, avis, espace professeur |
| Apprentissage | `learning` | Inscriptions, progression, quiz, devoirs, parcours, certificats vérifiables (page + PDF), badges |
| Achat des formations | `marketplace` | Commandes, Stripe Checkout, webhook signé, codes promo, taxes, remboursements, mensualités, abonnement « Notions de base », cadeaux, licences d'équipe, versements aux professeurs (Stripe Connect) |
| IA pédagogique | `ai_engine` | Assistant de leçon, génération de quiz, recommandations (API Claude) |
| Autres | `analytics`, `notifications`, `chat`, `live`, `cohortes`, `pages`, `api` | Statistiques, notifications + courriels + push, messagerie, séances en direct, sessions à places limitées, pages publiques + infolettre, API REST de l'application mobile |

**Ce qui manque pour devenir l'entreprise décrite (AI + Software + Automation + Education) :**
les divisions Batch AI, Batch Software et Batch Automation, un commerce **générique** (logiciels, services, agents, abonnements),
les espaces client, le support, le blog et la documentation, des rôles extensibles, l'API v1, les tâches de fond (Celery),
Docker, la CI/CD et la documentation technique.

**Objectif d'affaires :** au moins **10 000 $ de revenus par mois**. L'architecture vend donc dès le départ :
des forfaits de services (sites, applications, agents IA, automatisations) avec acompte en ligne, des abonnements
(logiciels, agents, Academy tout inclus) et des formations. Un tableau des revenus suit l'objectif mois par mois.

## 2. Architecture retenue

**Une seule architecture principale : Django (gabarits serveur) + Django REST Framework pour l'API.**
Pas de Next.js : le site existant est en gabarits Django, bien référencé, et une deuxième application frontale doublerait
le travail sans apporter de valeur aujourd'hui. L'API v1 permet d'ajouter plus tard une application React ou mobile.

```
                 Navigateur / application mobile / clients API
                                   │
                         Nginx (HTTPS) ─ fichiers statiques (WhiteNoise)
                                   │
                    Gunicorn ─ Django 5.2 (config/)
   ┌───────────────┬───────────────┼────────────────┬──────────────────┐
 Pages (gabarits)  API REST /api/v1/  Admin /admin/   Webhooks (Stripe, automatisations)
   │                     │                                │
   └──────── couche services (logique métier, une par application) ─────┘
                                   │
         PostgreSQL (production) · SQLite (local)      Redis ── Celery worker + Celery Beat
                                   │                               │
               Stripe · fournisseurs IA (Anthropic, OpenAI…) · intégrations (courriel, Slack, webhooks…)
```

### Applications Django (modulaires, une responsabilité chacune)

| Application | Rôle | Adresses publiques |
|---|---|---|
| `core` | Marque et divisions, design system, journal d'audit, santé, SEO, tâches communes, validateurs | `/health/`, `/design-system/` |
| `accounts` | Utilisateurs, profil, **rôles extensibles**, authentification, sécurité | `/compte/…` |
| `catalog` | **Batch Software** : produits logiciels (SaaS, applications, API, outils développeurs) | `/software/…` |
| `academy` | **Batch Academy** : façade des formations (s'appuie sur `courses` et `learning`) | `/academy/…` |
| `courses`, `learning`, `marketplace` | Contenu des formations, apprentissage, achat des formations (existant) | `/formations/`, `/apprendre/`… |
| `billing` | Commerce générique : commandes, paiements, factures, plans et abonnements, webhooks Stripe | `/billing/…` |
| `solutions` | Forfaits de services et demandes de devis, pages Solutions et Pricing | `/solutions/`, `/pricing/` |
| `agents` | **Batch AI** : fournisseurs, modèles, agents, outils, conversations, consommation | `/ai/…` |
| `automation` | **Batch Automation** : workflows, étapes, intégrations, exécutions | `/automation/…` |
| `dashboard` | Espaces utilisateur et client | `/dashboard/…`, `/client/…` |
| `support` | Tickets de support | `/client/support/` |
| `content` | Blog et documentation | `/blog/`, `/docs/` |
| `api` | API REST : ancienne API (mobile) + **API v1** | `/api/`, `/api/v1/` |
| `ai_engine`, `analytics`, `notifications`, `chat`, `live`, `cohortes`, `pages` | Existant, conservé | — |

### Organisation du code dans chaque application

`models.py` (données) · `services.py` (logique métier, jamais dans les vues) · `views.py` (pages) · `urls.py` ·
`admin.py` · `tasks.py` (Celery) · `permissions.py` si besoin · `serializers` dans `api/v1/` ·
sous-paquets dédiés quand une abstraction le demande : `agents/providers/`, `automation/integrations/`.

## 3. Dépendances entre les fonctionnalités

```
accounts (User, Role) ─┬─> billing (Order, Payment, Subscription) ─┬─> dashboard / client
                       │        ▲                                   │
core (divisions, audit)│        │ vend                              └─> support
                       ├─> catalog (Product) ──────┐
                       ├─> agents (AIAgent) ───────┤── plans d'abonnement (billing.SubscriptionPlan)
                       ├─> automation (Workflow) ──┘   quotas : messages IA, exécutions de workflows
                       ├─> academy → courses / learning / marketplace (existant)
                       └─> content (blog, docs liés aux produits)
billing ── Stripe (webhook commun /paiement/webhook/) ; notifications ← billing, support, automation
Celery ← billing (factures PDF, courriels), agents (réponses IA), automation (exécutions), notifications
```

Ordre imposé par ces dépendances = ordre de la section 28 : configuration → comptes et rôles → design → Software →
Academy → commerce → AI → Automation → espaces client → administration → API → tâches → tests → sécurité → SEO → docs → CI/CD.
Les plans d'abonnement sont créés en phase 7 mais **pensés dès la phase 5** (un plan peut viser un produit, un agent ou l'Academy).

## 4. Risques identifiés

| Risque | Conséquence | Mesure prise |
|---|---|---|
| Casser l'existant en production (398 tests) | Ventes de formations bloquées | Nouvelles applications à côté ; aucune table existante supprimée ; toute la suite de tests relancée à chaque phase |
| Serveur actuel de 512 Mo : PostgreSQL + Redis + Celery n'y tiennent pas | Plantages | Celery s'exécute **immédiatement** (sans Redis) quand `REDIS_URL` est vide ; Docker prêt pour un serveur plus grand plus tard |
| Dépendance à un seul fournisseur IA | Coûts, pannes | Abstraction `AIProvider` (Anthropic, OpenAI, compatible OpenAI, factice) |
| Deux paiements Stripe en parallèle (formations et commerce générique) | Webhooks mélangés | Un seul point d'entrée webhook ; chaque session Stripe porte `metadata.kind`, chaque module ne traite que les siens |
| Appels sortants des automatisations | Attaque SSRF vers le réseau interne | Adresses privées, locales et de métadonnées refusées avant chaque appel |
| Clés API dans la base | Fuite de secrets | La base ne stocke que le **nom** de la variable d'environnement, jamais la clé |
| Contenu non vérifié (prix, chiffres) | Tromper les clients | Prix de départ marqués « à valider », modifiables dans l'administration |

## 5. Performance (section 26)

Index sur les champs filtrés (`slug`, `status`, `user` + date), `select_related` / `prefetch_related` dans toutes les listes
(couche services), pagination (pages et API), cache (Redis si présent, sinon mémoire), compression GZip des pages et
fichiers statiques compressés (WhiteNoise), images en `loading="lazy"`, images téléversées réduites automatiquement,
traitements longs (IA, workflows, PDF, courriels) en tâches Celery.

Mesures en place et vérifiées par les tests :

| Mesure | Où | Test |
|---|---|---|
| Fiche produit en nombre fixe de requêtes (≤ 8, quel que soit le nombre de fonctionnalités) | `catalog/services.py` | `test_detail_query_count_is_bounded` |
| Progression d'un étudiant en 4 requêtes pour tous ses cours | `academy/services.py` | `test_progress_is_computed_in_bulk` |
| Cache de la page Academy (clé renouvelée dès qu'un cours change) | `academy/services.py` | `tests/test_academy.py` |
| Compression GZip des pages | `config/settings.py` | `test_gzip_compression` |
| Images téléversées réduites et recompressées | `core/images.py` | `test_uploaded_image_is_resized` |
| Pagination de toutes les listes (pages et API, 100 éléments au plus) | vues, `api/v1/views.py` | `test_courses_pagination_and_filter` |
| Index : `slug`, `status`, `division`, (`user`, date) sur les tables les plus lues | `*/models.py` | migrations |
