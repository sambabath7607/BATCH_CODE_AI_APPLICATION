# Suivi du chantier BATCH CODE IA

Statut : terminé

Source : [docs/CAHIER_DES_CHARGES.md](docs/CAHIER_DES_CHARGES.md) (sections 1 à 31, avec l'image de l'arbre de marque) + objectif de revenus de **10 000 $ par mois**.
Travail **en local uniquement** (dossier du Bureau). Rien sur le site en ligne, le serveur ou GitHub sans l'accord du propriétaire.

Règles du suivi :
- Chaque point a un numéro. On coche `[x]` seulement quand c'est fait **et** vérifié.
- `→ preuve:` donne le ou les fichiers qui prouvent le travail ; `python tools/suivi.py` vérifie qu'ils existent.
- L'agent de suivi (`.claude/agents/suivi-projet.md`) compare le cahier des charges, cette liste et le code, et signale les oublis.
- Le rappel automatique (`.claude/settings.json`, crochet « Stop ») empêche de terminer tant qu'il reste des points non cochés.
- Les phases se font **dans l'ordre** de la section 28.

## Phase 1 — Architecture générale (sections 1, 2, 18, 27, 30)
- [x] P1.1 Analyse des besoins et de l'existant → preuve: docs/architecture.md
- [x] P1.2 Architecture proposée : modules et applications Django, une seule architecture (gabarits Django + API REST) → preuve: docs/architecture.md
- [x] P1.3 Arbre de marque (4 divisions et sous-divisions de l'image) dans le code → preuve: core/divisions.py
- [x] P1.4 Base de données conçue avant le code, relations documentées → preuve: docs/database.md
- [x] P1.5 Dépendances entre fonctionnalités et risques identifiés → preuve: docs/architecture.md
- [x] P1.6 Décisions importantes documentées → preuve: docs/decisions.md
- [x] P1.7 Arborescence créée (nouvelles applications : core, catalog, agents, automation, billing, solutions, support, content, dashboard, academy) → preuve: core/apps.py, catalog/apps.py, agents/apps.py, automation/apps.py, billing/apps.py, solutions/apps.py, support/apps.py, content/apps.py, dashboard/apps.py, academy/apps.py

## Phase 2 — Configuration + Docker + PostgreSQL (sections 3, 21, 23, 24)
- [x] P2.1 Environnements development / staging / production (DJANGO_ENV) → preuve: config/settings.py
- [x] P2.2 .env.example complet (DATABASE_URL, SECRET_KEY, DEBUG, ALLOWED_HOSTS, AI_PROVIDER_API_KEY, STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, REDIS_URL…) sans vrai secret → preuve: .env.example
- [x] P2.3 PostgreSQL en production (DATABASE_URL), SQLite possible en local → preuve: config/settings.py
- [x] P2.4 Dockerfile → preuve: Dockerfile
- [x] P2.5 docker-compose.yml (web, db, redis, worker, beat) → preuve: docker-compose.yml
- [x] P2.6 .dockerignore et script de démarrage du conteneur → preuve: .dockerignore, docker/entrypoint.sh
- [x] P2.7 Celery + Redis configurés (exécution immédiate sans Redis en local) → preuve: config/celery.py
- [x] P2.8 Cache (Redis si disponible, sinon mémoire) → preuve: config/settings.py
- [x] P2.9 Journalisation (logging) configurée → preuve: config/settings.py

## Phase 3 — Authentification + utilisateurs + rôles (section 5)
- [x] P3.1 Inscription, connexion, déconnexion (existant vérifié) → preuve: accounts/views.py
- [x] P3.2 Courriel de vérification (existant vérifié) → preuve: accounts/views.py
- [x] P3.3 Mot de passe oublié + réinitialisation + changement de mot de passe → preuve: accounts/views.py
- [x] P3.4 Gestion du profil (modèle Profile : avatar, entreprise, téléphone, pays, site) → preuve: accounts/models.py
- [x] P3.5 Sessions et sécurité (2FA, limitation des essais, cookies sécurisés) → preuve: accounts/security.py
- [x] P3.6 Rôles : Visitor, User, Student, Customer, Instructor, Staff, Admin, SuperAdmin → preuve: accounts/roles.py
- [x] P3.7 Modèle Role extensible (ajout de rôles sans changer le code) + groupes de permissions → preuve: accounts/models.py
- [x] P3.8 Permissions réutilisables (décorateurs, permissions DRF) → preuve: accounts/permissions.py
- [x] P3.9 Fonction d'ajout de rôle (`add_role`) prête pour le commerce (Customer au premier paiement, branché en P7.14) → preuve: accounts/roles.py

## Phase 4 — Design system + gabarit global (section 17)
- [x] P4.1 Couleurs (une couleur par division), typographie → preuve: static/css/design-system.css
- [x] P4.2 Boutons, cartes, formulaires, navigation, tableaux, badges, modales, notifications → preuve: static/css/design-system.css
- [x] P4.3 Page de démonstration du design system → preuve: templates/core/design_system.html
- [x] P4.4 Gabarit global : menu avec AI, Software, Automation, Academy, Solutions, Pricing, Blog, Documentation → preuve: templates/base.html
- [x] P4.5 Mobile d'abord, responsive, accessible (contrastes, focus, aria) → preuve: static/css/design-system.css
- [x] P4.6 Gabarit de page de division réutilisable → preuve: templates/core/division_base.html

## Phase 5 — Batch Software (section 8, pages /software/)
- [x] P5.1 Modèles : ProductCategory, Product, ProductFeature, ProductVersion, ProductImage → preuve: catalog/models.py
- [x] P5.2 Produit : nom, slug, description, logo, images, fonctionnalités, documentation, prix, plans, version, statut, lien, catégorie → preuve: catalog/models.py
- [x] P5.3 Types : SaaS, application web, API, outil développeur (extensible) → preuve: catalog/models.py
- [x] P5.4 Pages /software/, /software/products/, /software/<produit>/ → preuve: catalog/urls.py, templates/catalog/product_detail.html
- [x] P5.5 Administration des produits → preuve: catalog/admin.py
- [x] P5.6 Couche services (requêtes optimisées) → preuve: catalog/services.py

## Phase 6 — Batch Academy (section 10, pages /academy/)
- [x] P6.1 Structure existante vérifiée : Course, Module, Lesson (vidéo, exercice, quiz), Enrollment, Progress, Certificate, Learning Path → preuve: courses/models.py, learning/models.py
- [x] P6.2 Catégories de l'Academy : Programming, Python, Django, AI, DevOps, Automation → preuve: academy/services.py
- [x] P6.3 Pages /academy/, /academy/courses/, /academy/courses/<cours>/, /academy/learning-paths/, /academy/instructors/ → preuve: academy/urls.py
- [x] P6.4 Espace étudiant : /academy/dashboard, /academy/my-courses, /academy/progress, /academy/certificates → preuve: academy/views.py
- [x] P6.5 Cours gratuits et payants, documents, projets (vérifiés) → preuve: academy/services.py
- [x] P6.6 Pistes de l'Academy reliées aux cours (filtre par piste, page de piste) → preuve: templates/academy/track.html

## Phase 7 — Commerce + commandes + paiements (section 11 + objectif 10 000 $)
- [x] P7.1 Modèles : Order, OrderItem (génériques : logiciels, services, agents), Payment, Invoice → preuve: billing/models.py
- [x] P7.2 SubscriptionPlan, Subscription (tout produit, agent ou Academy) → preuve: billing/models.py
- [x] P7.3 Paiement unique (Stripe Checkout) → preuve: billing/services.py
- [x] P7.4 Abonnement, renouvellement, annulation → preuve: billing/services.py
- [x] P7.5 Remboursement → preuve: billing/services.py
- [x] P7.6 Factures (numéro, PDF) → preuve: billing/invoices.py
- [x] P7.7 Historique des paiements → preuve: billing/models.py
- [x] P7.8 Webhooks Stripe sécurisés (signature vérifiée, idempotence) → preuve: billing/webhooks.py
- [x] P7.9 Aucune donnée de carte stockée (Stripe seulement) → preuve: docs/payments.md
- [x] P7.10 Forfaits de services (sites, applications, agents IA, automatisations) avec acompte en ligne → preuve: solutions/models.py
- [x] P7.11 Demande de devis (formulaire + notification à l'administrateur) → preuve: solutions/views.py
- [x] P7.12 Page /pricing/ (abonnements + forfaits) et /solutions/ → preuve: templates/solutions/pricing.html, templates/solutions/solutions.html
- [x] P7.13 Le paiement des formations existant continue de fonctionner (webhook commun) → preuve: marketplace/views.py
- [x] P7.15 Abonnement « Academy tout inclus » : accès à tous les cours publiés (revenu récurrent) → preuve: billing/access.py
- [x] P7.14 Le rôle Customer s'ajoute automatiquement au premier paiement → preuve: billing/services.py

## Phase 8 — Batch AI (section 7, pages /ai/)
- [x] P8.1 Modèles : AIProvider, AIModel, AIAgent, AgentConfiguration, AgentTool, AgentKnowledge → preuve: agents/models.py
- [x] P8.2 Agent : nom, description, system_prompt, modèle, fournisseur, outils, connaissances, configuration, statut, permissions → preuve: agents/models.py
- [x] P8.3 Abstraction AIProvider : AnthropicProvider, OpenAIProvider, fournisseur compatible, fournisseur factice pour les tests → preuve: agents/providers/base.py, agents/providers/anthropic.py, agents/providers/openai.py
- [x] P8.4 Conversations, messages, historique → preuve: agents/models.py
- [x] P8.5 Consommation, limites, coûts (AIUsage) → preuve: agents/services.py
- [x] P8.6 Journaux et permissions des agents → preuve: agents/services.py
- [x] P8.7 Outils utilisés par les agents (registre d'outils) → preuve: agents/tools.py
- [x] P8.8 Pages /ai/, /ai/agents/, /ai/copilots/, /ai/solutions/, /ai/<agent>/ + discussion avec un agent → preuve: agents/urls.py, templates/agents/agent_chat.html
- [x] P8.9 Traitement IA en tâche de fond (Celery) → preuve: agents/tasks.py

## Phase 9 — Batch Automation (section 9, pages /automation/)
- [x] P9.1 Modèles : Workflow, WorkflowStep, Integration, AutomationExecution, ExecutionLog → preuve: automation/models.py
- [x] P9.2 Déclencheurs (manuel, planifié, webhook, événement), actions, conditions → preuve: automation/engine.py
- [x] P9.3 Exécution, historique, journaux, erreurs, nouvelle tentative (retry), statut → preuve: automation/engine.py
- [x] P9.4 Abstraction Integration : Email, Webhook, Slack, Discord, Google, Microsoft, CRM, API externe (ajout facile) → preuve: automation/integrations/base.py, automation/integrations/registry.py
- [x] P9.5 Protection contre les appels vers des adresses internes (SSRF) → preuve: automation/integrations/http.py
- [x] P9.6 Pages /automation/, /automation/workflows/, /automation/integrations/, /automation/solutions/ → preuve: automation/urls.py
- [x] P9.7 Point d'entrée webhook signé pour déclencher un workflow → preuve: automation/views.py
- [x] P9.8 Exécution en tâche de fond + workflows planifiés → preuve: automation/tasks.py

## Phase 10 — Espaces client et utilisateur (sections 4 et 12)
- [x] P10.1 /dashboard/ (vue d'ensemble), profile, security, billing, orders, subscriptions, notifications → preuve: dashboard/urls.py
- [x] P10.2 /client/dashboard, products, subscriptions, invoices, support → preuve: dashboard/urls.py
- [x] P10.3 Le client voit : produits, formations, abonnements, factures, paiements, agents IA, automatisations, utilisation, tickets → preuve: templates/dashboard/client_dashboard.html
- [x] P10.4 Support : tickets et réponses (SupportTicket) → preuve: support/models.py

## Phase 11 — Administration (section 13)
- [x] P11.1 Administration de : utilisateurs, rôles, produits, formations, cours, agents IA, modèles IA, workflows, intégrations, commandes, paiements, abonnements, factures, certificats, blog, documentation, support, notifications → preuve: catalog/admin.py, agents/admin.py, automation/admin.py, billing/admin.py, content/admin.py, support/admin.py
- [x] P11.2 Tableau des revenus : ventes du mois, progression vers 10 000 $ → preuve: billing/admin_views.py
- [x] P11.3 Administration sécurisée (2FA, journal d'audit des actions) → preuve: core/models.py
- [x] P11.4 Analytics de la plateforme (section 2) : ventes par division, abonnés, usage IA, exécutions d'automatisation, tickets, demandes de devis → preuve: billing/admin_views.py, templates/billing/revenue_dashboard.html

## Phase 12 — API (section 14)
- [x] P12.1 /api/v1/auth/, users, products, courses, orders, payments, subscriptions, agents, automation, notifications → preuve: api/v1/urls.py
- [x] P12.2 Authentification, permissions, pagination, filtres, validation → preuve: api/v1/views.py
- [x] P12.3 Gestion des erreurs uniforme + versionnement → preuve: api/v1/exceptions.py
- [x] P12.4 Limitation du débit (throttling) → preuve: config/settings.py
- [x] P12.5 L'ancienne API /api/ (application mobile) continue de fonctionner → preuve: api/urls.py

## Phase 13 — Notifications + tâches de fond (section 20)
- [x] P13.1 Tâches : courriels, documents (factures PDF), IA, workflows, notifications, synchronisations, tâches planifiées → preuve: core/tasks.py, billing/tasks.py
- [x] P13.2 Planification Celery Beat (tâches existantes incluses) → preuve: config/celery.py
- [x] P13.3 Notifications pour les nouveaux événements (paiement, abonnement, ticket, workflow échoué) → preuve: billing/services.py

## Phase 14 — Tests (section 19)
- [x] P14.1 Tests modèles, authentification, rôles et permissions → preuve: tests/test_roles.py
- [x] P14.2 Tests commandes, paiements, abonnements, webhooks → preuve: tests/test_billing.py
- [x] P14.3 Tests formations et progression (Academy) → preuve: tests/test_academy.py
- [x] P14.4 Tests agents IA → preuve: tests/test_agents.py
- [x] P14.5 Tests workflows → preuve: tests/test_automation.py
- [x] P14.6 Tests API v1 → preuve: tests/test_api_v1.py
- [x] P14.7 Tests catalogue, solutions, support, contenu, tableaux de bord, santé → preuve: tests/test_platform_pages.py
- [x] P14.8 Toute la suite passe (anciens + nouveaux tests) → preuve: docs/rapport_tests.md

## Phase 15 — Sécurité (section 15)
- [x] P15.1 Secrets uniquement dans l'environnement (aucun secret dans le code) → preuve: docs/security.md
- [x] P15.2 CSRF, XSS, injection SQL, validation des entrées → preuve: docs/security.md
- [x] P15.3 Limitation du débit (connexion, API, formulaires) → preuve: docs/security.md
- [x] P15.4 Fichiers téléversés : types et tailles vérifiés → preuve: core/validators.py
- [x] P15.5 Journal d'audit (AuditLog) → preuve: core/models.py
- [x] P15.6 Sécurité des webhooks (Stripe + automatisation) → preuve: billing/webhooks.py, automation/views.py
- [x] P15.7 En-têtes de sécurité, comptes administrateurs protégés → preuve: config/settings.py

## Phase 16 — SEO + performance (sections 16 et 26)
- [x] P16.1 URLs propres, slugs, métadonnées, Open Graph, URL canonique → preuve: templates/base.html
- [x] P16.2 sitemap.xml avec les nouvelles pages, robots.txt à jour → preuve: pages/sitemaps.py
- [x] P16.3 Données structurées (Organization, Product, Course, BlogPosting, Service) → preuve: core/templatetags/seo_platform.py
- [x] P16.4 Image de partage 1200×630 (aperçu LinkedIn) → preuve: static/img/og-image.png
- [x] P16.5 Index, cache, pagination, select_related/prefetch_related (pas de N+1) → preuve: docs/architecture.md
- [x] P16.6 Compression, chargement différé des images, optimisation des images téléversées → preuve: core/images.py

## Phase 17 — Documentation (section 22)
- [x] P17.1 README.md à jour (installation, lancement local, Docker) → preuve: README.md
- [x] P17.2 docs/architecture.md, database.md, authentication.md, api.md, ai.md, automation.md, academy.md, payments.md, deployment.md, security.md → preuve: docs/architecture.md, docs/database.md, docs/authentication.md, docs/api.md, docs/ai.md, docs/automation.md, docs/academy.md, docs/payments.md, docs/deployment.md, docs/security.md
- [x] P17.3 Contenu de départ : divisions, produits, agents, forfaits, plans, articles, documentation (commande seed) → preuve: core/management/commands/seed_plateforme.py
- [x] P17.4 Blog et documentation publics (/blog/, /docs/) → preuve: content/urls.py

## Phase 18 — CI/CD + préparation du déploiement (section 25)
- [x] P18.1 GitHub Actions : tests → lint → sécurité → build → déploiement (sans identifiants inventés) → preuve: .github/workflows/ci.yml
- [x] P18.2 Configuration du lint → preuve: pyproject.toml
- [x] P18.3 Santé : /health/ et /api/health/ → preuve: core/views.py
- [x] P18.4 Guide de déploiement (serveur actuel + Docker) → preuve: docs/deployment.md
- [x] P18.5 Observabilité (section 21) : métriques (/metrics/ protégé), suivi des erreurs (courriel aux administrateurs, journal des erreurs), monitoring documenté → preuve: core/metrics.py, docs/observability.md

## Audit final (section 31)
- [x] A.1 Imports, routes, modèles, migrations (makemigrations --check) → preuve: docs/rapport_audit.md
- [x] A.2 Permissions, sécurité (check --deploy), API → preuve: docs/rapport_audit.md
- [x] A.3 Frontend et responsive vérifiés dans le navigateur (téléphone et ordinateur) → preuve: docs/rapport_audit.md
- [x] A.4 Variables d'environnement, Docker, dépendances → preuve: docs/rapport_audit.md
- [x] A.5 Problèmes détectés corrigés → preuve: docs/rapport_audit.md
- [x] A.6 Livrables de la section 31 (1 à 20) listés avec leur emplacement → preuve: docs/livrables.md
- [x] A.7 Agent de suivi passé une dernière fois : aucun oubli → preuve: docs/rapport_audit.md

## Phase 19 — Direction artistique et style UI (prompt du 13 nov. 2026, docs/CAHIER_DESIGN.md)
- [x] V1.1 Design system défini avant le code : palette, typographie, composants, navigation, layouts → preuve: docs/design.md
- [x] V1.2 Variables CSS --background --foreground --primary --primary-hover --secondary --muted --border --card --accent ; UNE couleur d'accent ; sombre par défaut + mode clair → preuve: static/css/tokens.css
- [x] V1.3 Suppression du style « IA cliché » : code animé, halos, dégradés partout, 4 couleurs d'accent → preuve: static/css/app.css
- [x] V1.4 Typographie sans-serif moderne (Inter), hiérarchie H1/H2/H3/corps → preuve: static/css/tokens.css
- [x] V1.5 Header : logo, AI, Software, Automation, Academy, Solutions, Pricing ; à droite Documentation, Connexion, Commencer ; menu mobile ; mega-menus utiles → preuve: templates/components/navbar.html
- [x] V1.6 Hero de l'accueil : titre fort, sous-titre, CTA principal et secondaire, visuel technologique sobre → preuve: templates/pages/home.html
- [x] V1.7 Les 4 divisions : carte, icône, titre, description, lien ; cartes cohérentes, hover subtil → preuve: templates/components/division_card.html
- [x] V1.8 Page Batch AI : hero « Une IA qui travaille pour vous », Agents, Copilots, Solutions, Platform ; cartes d'agents (nom, description, capacité, statut, Essayer / En savoir plus) → preuve: templates/components/agent_card.html
- [x] V1.9 Page Batch Software : catalogue SaaS (logo, nom, description, fonctionnalités, prix, CTA) → preuve: templates/components/product_card.html
- [x] V1.10 Page Batch Automation : schémas de workflows (déclencheur → action → condition → agent IA → résultat) + exemples → preuve: templates/components/workflow_card.html
- [x] V1.11 Page Batch Academy : cartes de cours (niveau, durée, progression, prix, professeur, CTA) ; espace étudiant avec barre latérale (Dashboard, Mes cours, Progression, Projets, Certificats, Paramètres) (réserve : la durée est le nombre de leçons ; une durée en heures demande un champ et une migration, décision du propriétaire) → preuve: templates/components/course_card.html, academy/urls.py
- [x] V1.12 Dashboards SaaS : barre latérale, en-tête, widgets (usage, projets, agents, automatisations, abonnements, cours, progression) (widgets Progression et Projets (dashboard/services.py)) → preuve: templates/dashboard/base.html
- [x] V1.13 Animations subtiles (150–300 ms), aucune animation permanente, respect de « réduire les animations » (.reveal 250 ms ; anciennes animations 600/700 ms supprimées) → preuve: static/css/tokens.css
- [x] V1.14 Responsive mobile-first : mobile, tablette, portable, bureau, grand écran ; aucun débordement ; boutons ≥ 44 px → preuve: docs/rapport_design.md
- [x] V1.15 Accessibilité : contrastes, clavier, labels, alt, focus visible, HTML sémantique → preuve: docs/rapport_design.md
- [x] V1.16 Composants réutilisables : Button, Card, Badge, Input, Select, Modal, Dropdown, Navbar, Sidebar, Footer, Tabs, Accordion, Toast, Alert, Table, Pagination, PricingCard, ProductCard, CourseCard, AgentCard, WorkflowCard → preuve: templates/core/design_system.html
- [x] V1.17 Footer : BATCH CODE IA (AI, Software, Automation, Academy), Entreprise (À propos, Carrières, Contact), Ressources (Documentation, Blog, Centre d'aide), Légal (Confidentialité, Conditions, Sécurité), réseaux, © → preuve: templates/components/footer.html
- [x] V1.18 Toutes les pages utilisent le même design system (anciennes pages comprises) ; tests à jour → preuve: docs/rapport_design.md
- [x] V1.19 Agent d'audit d'interface (contrastes, cibles tactiles, débordements) créé et passé (passé le 13 nov. 2026 : 16 remarques corrigées) → preuve: .claude/agents/audit-ui.md
