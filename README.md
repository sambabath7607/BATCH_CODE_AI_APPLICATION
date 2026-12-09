# BATCH CODE IA

**AI • SOFTWARE • AUTOMATION • EDUCATION** — plateforme technologique regroupant quatre divisions :

| Division | Adresse | Ce qu'on y trouve |
|---|---|---|
| **Batch AI** | `/ai/` | Agents, copilotes et assistants IA (Claude, OpenAI ou compatible), conversations, quotas et coûts |
| **Batch Software** | `/software/` | Catalogue de logiciels : SaaS, applications web, API, outils pour développeurs |
| **Batch Automation** | `/automation/` | Workflows (déclencheurs, conditions, actions, nouvelles tentatives) et intégrations |
| **Batch Academy** | `/academy/` | Formations, parcours, sessions, certificats (la plateforme de formation existante) |

Plus : forfaits de services et devis (`/solutions/`), tarifs (`/pricing/`), espaces utilisateur et client
(`/dashboard/`, `/client/`), support par tickets, blog (`/blog/`), documentation (`/docs/`), API REST v1 (`/api/v1/`),
administration complète avec tableau **Revenus et analytics** (objectif : 10 000 $ par mois).

Django 5.2 + Django REST Framework · PostgreSQL (SQLite en local) · Celery + Redis (facultatifs) · Stripe · Docker · GitHub Actions.

**Documentation technique :** [architecture](docs/architecture.md) · [base de données](docs/database.md) ·
[décisions](docs/decisions.md) · [authentification](docs/authentication.md) · [API](docs/api.md) · [IA](docs/ai.md) ·
[automatisation](docs/automation.md) · [Academy](docs/academy.md) · [paiements](docs/payments.md) ·
[déploiement](docs/deployment.md) · [sécurité](docs/security.md) · [observabilité](docs/observability.md) ·
[tests](docs/rapport_tests.md) · [cahier des charges](docs/CAHIER_DES_CHARGES.md) · [suivi du chantier](SUIVI.md)

## Installation et lancement local

**Option 1 — Python (le plus simple, aucun service à installer)**

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env             # Linux/macOS : cp .env.example .env — puis renseignez vos clés de test
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_plateforme --demo   # contenu de départ ; --demo = agents IA sans clé d'API
python manage.py runserver
```

Ouvrez http://localhost:8000 (administration : http://localhost:8000/admin/). Sans `REDIS_URL`, les tâches de fond
(courriels, factures, IA, workflows) s'exécutent tout de suite : rien d'autre à lancer.

**Option 2 — Docker (PostgreSQL, Redis, worker et beat inclus)**

```bash
docker compose up --build
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_plateforme --demo
```

**Tests :** `DJANGO_TESTING=1 python manage.py test` (PowerShell : `$env:DJANGO_TESTING=1; python manage.py test`).

---

## Plateforme de formation (Batch Academy) — détails

## Sommaire
1. [Démarrage](#démarrage)
2. [Ce que fait chaque partie](#ce-que-fait-chaque-partie)
   - [Commerce, apprentissage, sécurité](#commerce-apprentissage-sécurité)
3. [Éditeur de code intégré](#éditeur-de-code-intégré)
4. [Configuration](#configuration)
5. [Mise en production](#mise-en-production)
6. [Sécurité](#sécurité)
7. [Tests et vérifications](#tests-et-vérifications)
8. [Interface et fichiers du front-end](#interface-et-fichiers-du-front-end)
9. [Arborescence](#arborescence)

## Démarrage

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env            # puis renseignez vos clés (voir « Configuration »)
set -a; source .env; set +a

python manage.py migrate
python manage.py createsuperuser   # compte administrateur
python manage.py seed_demo         # facultatif : catégories, un professeur, un étudiant, un cours d'exemple
python manage.py runserver
```

Ouvrez http://localhost:8000. Les comptes de démonstration reçoivent un mot de passe aléatoire, affiché une seule fois par `seed_demo`.

## Ce que fait chaque partie

| Partie | Où | Contenu |
| --- | --- | --- |
| Pages du site | `pages/` | Accueil, Atelier de code, Projets, Ressources, À propos, FAQ, contact, infolettre, pages légales, `sitemap.xml`, `robots.txt`, site installable (manifeste + service worker) ; catalogue sous `/formations/` |
| Comptes et rôles | `accounts/` | Inscription étudiant ou professeur, profil, rôle administrateur réservé (jamais auto-attribué), tableau de bord étudiant |
| Cours et contenu | `courses/` | Catégories, cours, modules (obligatoires ou facultatifs), leçons texte, vidéo, PDF, quiz et exercices de code, ressources, avis |
| Espace professeur | `courses/instructor_views.py` | Création et publication, leçons, quiz, étudiants et progression, revenus et commission |
| Achat | `marketplace/` | Achat direct d'une formation (sans panier), codes promo, taxes, Stripe Checkout, webhook, factures, commission plateforme, remboursements, favoris, registre des versements aux professeurs |
| Apprentissage | `learning/` | Inscriptions, progression en %, prérequis, quiz corrigés automatiquement, devoirs notés, parcours, questions et réponses, badges et classement, certificat vérifiable (page et PDF) |
| Moteur IA | `ai_engine/` | Génération de quiz et de leçons, assistant sur une leçon (voit le code de l'étudiant), explication des erreurs, analyse des difficultés, recommandations |
| Suivi | `analytics/` | Journal d'activité, temps passé, tableau de bord administrateur |
| Notifications | `notifications/` | Notifications internes, courriels, rappels aux étudiants inactifs |
| API REST | `api/` | `/api/courses/`, `/api/lessons/<id>/`, `/api/me/enrollments/`, `/api/me/orders/`, `/api/checkout/`, `/api/instructor/courses/`, `/api/ai/…` |

### Commerce, apprentissage, sécurité

- **Codes promo** (administration → Coupons) : pourcentage ou montant, un cours précis ou tous, dates de validité, nombre d'utilisations maximal. Un code à 100 % inscrit sans passer par Stripe.
- **Taxes** : `TAX_RATES=TPS:5,TVQ:9.975` ajoute les taxes au prix (lignes séparées sur Stripe et sur la facture) ; `TAX_NUMBERS` s'affiche sur la facture. Vide par défaut : aucune taxe. La commission de la plateforme se calcule sur le prix avant taxes. **À valider avec votre comptable** (inscription aux taxes, seuils, règles de lieu de fourniture).
- **Parcours** (`/parcours/`, administration → Parcours) : suite de cours avec un prix de lot facultatif. Les cours déjà possédés sont déduits au prorata.
- **Remboursements** : dans « Mes achats ». Remboursement immédiat (via Stripe) si la commande a moins de `REFUND_WINDOW_DAYS` jours et si au plus `REFUND_MAX_PROGRESS` % du cours a été suivi ; sinon la demande attend un administrateur (administration → Demandes de remboursement → actions Accepter / Refuser). L'accès et le certificat sont retirés, la vente sort des revenus du professeur.
- **Une formation = un produit, un professeur choisi** : chaque formation se paie séparément. Le contenu est commun ; plusieurs professeurs peuvent l'enseigner. Un professeur postule (page de la formation), un administrateur accepte ou refuse (administration → « Course teachers », actions Accepter / Refuser). À l'achat, l'étudiant choisit parmi les professeurs acceptés ; **ce professeur reçoit 80 %** (`PLATFORM_COMMISSION_PERCENT`, 20 % par défaut pour la plateforme). Il voit les étudiants et les devoirs qui sont les siens.
- **Versements aux professeurs (Stripe Connect Express)** : « Espace professeur → Versements » ouvre l'inscription Stripe du professeur (identité et compte bancaire saisis chez Stripe, jamais chez vous). Les virements partent **après `PAYOUT_HOLD_DAYS` jours** (par défaut le délai de remboursement) via `python manage.py pay_instructors` : **à planifier chaque jour**. `--dry-run` affiche ce qui partirait. Un remboursement reprend le virement. L'ancien registre manuel (administration → Versements) reste disponible. Le suivi `account.updated` se fait au retour de l'inscription et à l'ouverture de la page (pas de webhook Connect). `CONNECT_COUNTRIES` (par défaut `CA`) limite les pays proposés.
- **Paiement en mensualités** : sur une formation d'au moins `INSTALLMENT_MIN_TOTAL` $, l'étudiant peut payer en `INSTALLMENT_OPTIONS` fois (3 ou 6 par défaut) ; c'est un abonnement Stripe annulé automatiquement après le dernier versement. L'accès démarre au premier paiement ; un paiement qui échoue de façon définitive retire l'accès. Les professeurs sont virés au prorata des mensualités reçues. **Définissez dans vos conditions la règle de remboursement des mensualités.**
- **Abonnement « Notions de base »** (`/abonnement/`, `SUBSCRIPTION_PRICE`) : accès aux petits cours cochés « Inclus dans l'abonnement » (administration → Cours). Il **ne remplace pas** les formations, qui restent payées une à une. À la fin de l'abonnement l'accès expire mais la progression est conservée. Les revenus de l'abonnement vont **entièrement à la plateforme**.
- **Cadeaux** : « Offrir cette formation » sur la page du cours. Le payeur choisit le professeur et reçoit un lien (ou le destinataire reçoit un courriel). Le destinataire active le cadeau une seule fois ; il obtient l'accès avec ce professeur. Remboursement automatique tant que le cadeau n'est pas activé, sur demande à un administrateur ensuite (l'accès est alors retiré).
- **Licences d'équipe** : « Licence d'équipe » sur la page du cours. N places (2 à `LICENSE_MAX_SEATS`), rabais de volume `LICENSE_DISCOUNTS` (`5:10,10:15,25:20` = 10 % dès 5 places…). Le responsable invite par courriel ou copie les liens depuis « Mes licences ». Même répartition 80/20 sur la commande entière. Chaque personne a son propre compte et sa propre progression ; l'équipe n'a pas de tableau de bord de suivi.
- **Favoris** : bouton sur la page d'un cours, liste dans « Mes favoris ».
- **Devoirs notés** : type de leçon « Devoir noté » ; l'étudiant écrit sa réponse, le professeur la note de 0 à 100 avec un commentaire (« Devoirs à corriger » dans la page du cours), chacun est notifié.
- **Questions et réponses** par cours (et par leçon), réservées aux inscrits et au professeur ; le texte est toujours échappé.
- **Badges, séries et classement** : calculés à partir de la progression réelle (10 points par leçon, 100 par cours). Le classement est **facultatif** : seuls les comptes qui l'ont choisi dans leur profil y apparaissent.
- **Certificat** : page imprimable et PDF (`reportlab`) avec code de vérification public.
- **Profil public du professeur** : `/professeurs/<nom d'utilisateur>/`.
- **Validation des cours** : avec `COURSE_REVIEW_REQUIRED=1`, « Publier » envoie le cours à un administrateur (administration → Cours → actions Valider / Refuser).
- **Sécurité des comptes** : blocage de 15 minutes après 5 échecs par compte (25 par adresse IP), enregistré en base donc valable avec plusieurs processus ; courriel à confirmer (exigé pour acheter et publier en production) ; double authentification par application (TOTP, RFC 6238, un code ne sert qu'une fois) ; la connexion de l'administration passe par la même porte.
- **Vos données** : export JSON et suppression du compte (anonymisation ; les factures sont conservées sans lien avec la personne) depuis « Mon profil ».
- **Sauvegarde** : `python manage.py backup_site --dir backups` crée un zip (données + fichiers téléversés). À planifier chaque jour et à copier hors du serveur.

**Application mobile** : dossier `mobile/` (Expo / React Native), voir `mobile/README.md`. Elle utilise l'API avec un jeton personnel (`/api/auth/login/`, double authentification comprise) ; **aucun achat dans l'application** (règles Apple et Google).

Parcours d'achat : page de la formation → « Acheter cette formation » → connexion si besoin → paiement Stripe → accès immédiat au cours. Une formation gratuite devient « S'inscrire gratuitement ».

## Éditeur de code intégré

Deux endroits : l'**Atelier de code** (`/atelier/`, public, sans compte) et les leçons de type **« Exercice de code »**.

| Langage | Comment il s'exécute |
| --- | --- |
| Python | Pyodide (WebAssembly) dans le navigateur |
| JavaScript | Web Worker (sans accès réseau) |
| HTML | Aperçu en direct de la page |
| CSS | Aperçu en direct sur une page HTML fournie par le professeur |
| SQL | Vraie base SQLite (sql.js) recréée à chaque exécution à partir des instructions du professeur |

- **Rien n'est exécuté sur votre serveur** et le code de l'étudiant n'est pas envoyé : tout se passe dans son navigateur.
- **Isolation** : l'exécution et les aperçus tournent dans un `<iframe sandbox="allow-scripts">` (sans cookies ni accès au site), avec une politique de contenu stricte pour les aperçus. Une exécution est arrêtée au bout de 10 secondes (boucle infinie).
- **Espace professeur** : choisir le type « Exercice de code », puis le langage, les consignes, le code de départ, et au besoin le contexte (page HTML pour le CSS, création des tables pour le SQL) et le résultat attendu.
- Le « résultat attendu » est une aide pédagogique côté navigateur, pas une preuve de réussite : la leçon se termine avec « Marquer comme terminée ».
- **Python** se charge depuis le CDN jsDelivr (≈ 10 Mo, une fois par navigateur). Pour l'héberger vous-même, copiez le dossier du paquet npm `pyodide` sur votre serveur et réglez `PYODIDE_BASE_URL`. SQLite (sql.js) est déjà livré dans `static/vendor/sqljs/`.
- L'assistant IA reçoit le code de l'étudiant avec sa question (traité comme donnée) et explique l'erreur sans écrire toute la solution.

## Configuration

### Stripe (mode test)
1. Créez un compte Stripe et copiez vos clés de test dans `.env` (`STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`).
2. Pour recevoir les confirmations de paiement en local : `stripe listen --forward-to localhost:8000/paiement/webhook/`, puis copiez le secret `whsec_…` dans `STRIPE_WEBHOOK_SECRET`.
3. Carte de test : `4242 4242 4242 4242`, date future quelconque, CVC quelconque.

L'inscription de l'étudiant passe par deux voies indépendantes et sans doublon : le retour de paiement (qui vérifie la session auprès de Stripe) et le webhook (qui vérifie la signature). Sans clé Stripe, le paiement affiche un message clair et rien n'est accordé.

### IA (API Claude)
Renseignez `ANTHROPIC_API_KEY`. Le modèle se règle avec `ANTHROPIC_MODEL` (par défaut `claude-sonnet-5-5`). Sans clé, les fonctions IA affichent un message et les recommandations retombent sur une sélection par catégorie. Chaque utilisateur est plafonné à 40 requêtes IA par 24 h (`ai_engine/services.py`, `DAILY_LIMIT`).

### Messagerie, séances en direct, connexion sociale, vidéo, notifications, anglais

**Messagerie** : l'étudiant écrit à son professeur depuis la page du cours (`/messages/`). Seuls les deux participants lisent la conversation ; 30 messages par heure au plus.

**Séances en direct** (`/seances/`) : classes de groupe et rendez-vous individuels, par Jitsi Meet intégré. `JITSI_DOMAIN` (par défaut `meet.jit.si`, réservé aux essais : en production, utilisez votre propre serveur Jitsi ou JaaS). La salle ouvre 15 min avant et ferme 30 min après. Rappels : planifiez `python manage.py send_live_reminders` toutes les 10 minutes.

**Connexion Google / GitHub** : créez une application OAuth chez chaque fournisseur, URL de retour `SITE_URL/compte/social/google/retour/` (ou `/github/retour/`), puis réglez `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`. Un bouton n'apparaît que si ses clés existent. Un compte existant n'est jamais lié automatiquement par son courriel ; la double authentification reste exigée.

**Vidéo hébergée** : le professeur peut téléverser un fichier (MP4/WebM/MOV, `VIDEO_MAX_MB`, 500 par défaut) avec sous-titres WebVTT ; il est servi sans adresse publique, avec lecture par plages. Option Mux : `MUX_TOKEN_ID`, `MUX_TOKEN_SECRET`, `MUX_SIGNING_KEY_ID`, `MUX_SIGNING_PRIVATE_KEY`, `MUX_WEBHOOK_SECRET` ; adresse du webhook : `SITE_URL/mux/webhook/`. Pour les gros fichiers, augmentez le délai de gunicorn (`--timeout 300`).

**Notifications push (mobile)** : `PUSH_ENABLED=1` (service Expo). Il faut un `projectId` EAS dans `mobile/app.json`.

**Tableau de bord d'équipe** : le responsable d'une licence voit la progression de chaque place (page de gestion de la licence) ; l'employé en est averti sur la page d'activation. Export CSV disponible.

**Anglais** : le français est la langue d'origine et n'a pas de préfixe (`/formations/`) ; l'anglais est sous `/en/` (`/en/formations/`). Chaque page porte `canonical` et `hreflang` (fr, en, x-default) et le sitemap liste les deux versions ; `robots.txt` bloque les espaces privés dans les deux langues. Une adresse sans préfixe est toujours en français, quelle que soit la langue du navigateur (c'est ce que Google demande) ; le sélecteur du pied de page change de langue. Les webhooks Stripe et Mux, le retour OAuth, le sitemap et le service worker restent sans préfixe. Les courriels et les notifications suivent la langue de **leur destinataire** (champ `User.language`, fixé à l'inscription et à chaque changement de langue ou enregistrement de l'application). Les textes sont dans `locale/en/LC_MESSAGES/django.po` ; après modification : `python tools/compile_messages.py` (ou `python manage.py compilemessages` avec gettext) et `python tools/missing_messages.py` pour lister ce qui n'est pas encore traduit (la suite de tests échoue s'il en reste). Les textes de `{% trans %}` qui contiennent un `%` s'écrivent avec `%%` dans le catalogue.

**Sous-titres automatiques et transcription** : sur une leçon vidéo téléversée, le bouton « Générer les sous-titres » envoie la piste audio (extraite avec `ffmpeg`, présent sur la plupart des hébergeurs) à un service de transcription compatible avec l'API OpenAI : `TRANSCRIBE_API_KEY` (obligatoire pour activer la fonction), `TRANSCRIBE_API_URL` (par défaut `https://api.openai.com/v1`, ou un serveur Whisper à vous), `TRANSCRIBE_MODEL` (`whisper-1`). Le résultat devient le fichier de sous-titres de la leçon et le texte s'affiche sous la vidéo (« Transcription »), y compris pour des sous-titres déposés à la main. Sans `ffmpeg`, seules les vidéos de moins de 24 Mo passent. Avec Mux, une case demande les sous-titres générés par Mux (langues prises en charge par Mux).

**Calendrier** : chaque séance a un fichier `.ics` et des liens « Google » et « Outlook » ; chaque membre a aussi une adresse d'abonnement personnelle (page Séances) à ajouter dans Google Agenda, Outlook ou Apple Calendrier. Cette adresse contient une signature : il ne faut pas la partager.

**Enregistrement des séances** : le professeur indique à la création que la séance sera enregistrée (les inscrits en sont informés dans la salle), puis dépose après coup la vidéo (MP4/WebM) ou un lien https. Les inscrits sont prévenus et revoient l'enregistrement depuis la page de la séance (lecture protégée, jamais d'adresse publique). L'enregistrement lui-même se fait avec l'outil de votre serveur Jitsi (Jibri) ou de JaaS, ou avec un enregistreur d'écran : `meet.jit.si` n'offre pas d'enregistrement serveur.

### Rappels aux étudiants inactifs
`python manage.py send_reminders --days 7` : à planifier une fois par jour (cron ou planificateur de l'hébergeur).

## Mise en production

Les réglages de sécurité s'activent tout seuls quand `DJANGO_DEBUG=0` (redirection HTTPS, cookies sécurisés, HSTS, en-têtes). Il reste à faire de votre côté :

1. Variables d'environnement (voir `.env.example`) : `DJANGO_DEBUG=0`, une vraie `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `SITE_URL` en `https://…`.
2. Une base **PostgreSQL** à la place de SQLite (le développement utilise SQLite).
3. Un stockage **persistant et privé** pour les fichiers téléversés (PDF, ressources) : le dossier `media/` local convient au développement seulement. Ces fichiers ne sont jamais servis par une URL publique, uniquement par des vues protégées.
4. Un serveur de courriel réel (`EMAIL_BACKEND`) : la vérification du courriel, les confirmations d'achat et les réponses en dépendent.
5. Lancer : `python manage.py collectstatic --noinput`, puis `gunicorn config.wsgi` derrière HTTPS. WhiteNoise sert les fichiers statiques.
6. Stripe : passer en mode réel et déclarer l'adresse du webhook `https://votre-domaine/paiement/webhook/`.
7. `python manage.py check --deploy` doit ne plus signaler que HSTS « sous-domaines / preload » (à décider selon votre domaine).

## Sécurité

- Le contenu payant n'est servi qu'aux inscrits, au professeur du cours ou en aperçu gratuit ; les PDF et ressources passent par une vue protégée.
- Les professeurs ne modifient que leurs cours ; l'espace professeur et les statistiques sont fermés aux étudiants.
- Les prix et commissions sont calculés côté serveur ; les secrets viennent de l'environnement.
- Le contenu fourni à l'IA est isolé dans des balises et traité comme des données ; la réponse de l'IA est affichée comme du texte, jamais comme du HTML.
- Le code des étudiants et celui des exercices s'exécute dans un iframe isolé (origine opaque), jamais avec la session de l'utilisateur.

## Tests et vérifications

```bash
DJANGO_TESTING=1 python manage.py test tests      # 316 tests
python manage.py check
python manage.py makemigrations --check --dry-run
```

Les tests couvrent : codes promo, taxes, parcours, remboursements, devoirs, questions, badges, PDF, double authentification (avec le vecteur du RFC 6238), blocage des essais, export et suppression de compte, sauvegarde, pages légales, contact et infolettre, rôles, achat Stripe simulé (montants, commission, rejeu, webhook signé), accès protégés, prérequis, quiz, certificat, API, IA simulée, éditeur de code (leçons, langages, fichiers livrés) et affichage de chaque page. Ils utilisent un dossier de fichiers temporaire : rien n'est écrit dans `media/`.

## Interface et fichiers du front-end

- Thème sombre (fond marine, bleu, vert, violet) défini par les variables en tête de `static/css/app.css`.
- Polices Poppins (titres) et Inter (texte) dans `static/fonts/` (licences incluses).
- Page d'accueil : scène 3D en WebGL (three.js). Sans WebGL, `static/img/hero.svg` s'affiche à la place.
- Logo (`static/img/logo.svg`), icône d'onglet (`static/img/favicon.svg`) et illustration de secours (`static/img/hero.svg`) : à remplacer par vos fichiers définitifs, sans toucher au code.
- Les fichiers `static/js/hero3d.js` et `static/js/codelab.js` sont générés. Pour les modifier :

```bash
cd frontend
npm install
npm run build          # sources : hero3d.src.js, codelab.src.js
```

- Régénérer le logo : `pip install fonttools brotli && python frontend/make_logo.py`.
- Licences tierces : `frontend/LICENSE-three.txt`, `static/vendor/sqljs/LICENSE-sqljs.txt`, `static/fonts/LICENSE-*.txt`. CodeMirror et Pyodide (licences MIT et MPL) sont inclus dans le JavaScript généré ou chargés depuis leur CDN.

## Arborescence

```
config/        réglages (environnements), URL racine, Celery (tâches planifiées)
core/          marque et divisions, design system, journal d'audit, santé, métriques, SEO, tâches communes, validateurs
accounts/      utilisateurs, profil, rôles extensibles, authentification, 2FA
catalog/       Batch Software : produits, catégories, fonctionnalités, versions, images
academy/       Batch Academy : pages de la division, pistes, espace étudiant, certificats
courses/       cours, modules, leçons, avis ; espace professeur
learning/      inscriptions, progression, quiz, devoirs, parcours, certificats
marketplace/   achat des formations, Stripe, mensualités, abonnement « Notions de base », cadeaux, licences
billing/       commerce de la plateforme : commandes, registre des paiements, factures, plans, abonnements, revenus
solutions/     forfaits de services, demandes de devis, pages Solutions et Tarifs
agents/        Batch AI : fournisseurs (providers/), modèles, agents, outils, conversations, consommation
automation/    Batch Automation : workflows, moteur, intégrations (integrations/), exécutions, webhooks
dashboard/     espaces /dashboard/ et /client/
support/       tickets de support
content/       blog et documentation (Markdown sûr)
ai_engine/     assistant des leçons (API Claude)
analytics/ notifications/ chat/ live/ cohortes/ pages/   modules existants
api/           ancienne API (application mobile) et api/v1/ (API REST versionnée)
docs/          documentation technique
docker/ Dockerfile docker-compose.yml .github/workflows/   conteneurs et CI/CD
templates/ static/ frontend/ mobile/ tests/ tools/
```

## Ce qui n'est pas inclus (volontairement ou faute de pouvoir le tester ici)

- **Pages légales** : ce sont des modèles. Faites-les relire par un juriste (Loi 25 au Québec, taxes, droit de la consommation) avant d'ouvrir le site, puis réglez `LEGAL_REVIEWED=1` pour retirer l'avis.
- **Mux, connexion Google/GitHub, notifications push** : écrits selon la documentation de chaque service mais **jamais testés contre les vrais services** (clés requises). Le lecteur Mux est chargé depuis un CDN, non vérifié ici.
- **Séances en direct** : `meet.jit.si` convient aux essais seulement ; prévoyez votre serveur Jitsi ou JaaS.
- **Version anglaise** : site, formulaires, courriels, notifications et application mobile sont traduits ; le contenu créé par les utilisateurs (cours, messages, questions) ne l'est pas, et les pages légales anglaises sont une traduction de modèles à faire relire. L'administration reste en français. Le site n'est pas redirigé selon la langue du navigateur.
- **Sous-titres automatiques** : écrits d'après l'API de transcription OpenAI, jamais essayés avec un vrai service ; la qualité dépend de la langue et de l'audio, d'où la consigne de relire. Les sous-titres Mux n'ont pas été essayés non plus.
- **Enregistrement des séances** : le site conserve et diffuse l'enregistrement mais ne le produit pas (voir plus haut).
- **Hors ligne (mobile)** : lecture des leçons téléchargées ; marquage « terminé », réponses aux quiz et devoirs sont mis en attente puis envoyés au retour du réseau (la note du quiz arrive alors). Jamais testé sur un appareil réel.
- **Stripe réel** : Connect, mensualités, abonnement, cadeaux et licences sont testés avec des simulations seulement ; faites un parcours complet en mode test (avec `stripe listen`) avant le lancement. Les taxes sur les virements aux professeurs, les contrats avec les professeurs et la fiscalité sont à voir avec votre comptable.
- **Application mobile** : testée dans le navigateur contre l'API ; **jamais sur un appareil réel**. La publication sur l'App Store et Google Play demande vos comptes développeur (Apple : 99 $/an, Google : 25 $ une fois) et une revue des magasins.
- **Stockage cloud (S3)** des fichiers et un service externe de suivi des erreurs : à ajouter selon votre hébergeur (les erreurs sont déjà envoyées par courriel aux administrateurs, voir `docs/observability.md`).
- **Paiement réel** : Stripe n'a été testé qu'avec des simulations ; faites un achat en mode test avec vos clés avant le lancement.
#   B A T C H _ C O D E _ A I _ A P P L I C A T I O N  
 