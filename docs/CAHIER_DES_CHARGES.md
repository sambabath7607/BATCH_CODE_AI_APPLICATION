# Cahier des charges — plateforme BATCH CODE IA

> Texte fourni par le propriétaire le 10 novembre 2026 (copie fidèle). Objectif de revenus ajouté le 11 novembre 2026 : **au moins 10 000 $ par mois**.

```text
Tu es un architecte logiciel senior, ingénieur full-stack, architecte cloud, expert UX/UI, SEO et spécialiste des plateformes SaaS/IA.

Ta mission est de CONSTRUIRE de manière complète, propre, évolutive et professionnelle la plateforme technologique BATCH CODE IA.

IMPORTANT :

* Ne construis pas seulement une landing page.
* Ne fais pas un prototype jetable.
* Ne commence pas à coder avant d’avoir analysé l’architecture globale.
* Ne prends pas de décisions qui risquent de bloquer les développements futurs.
* Évite les allers-retours inutiles.
* Avant de créer les fichiers, établis une architecture globale cohérente.
* Identifie toutes les dépendances entre les fonctionnalités.
* Si une fonctionnalité future nécessite une décision d’architecture maintenant, prends cette décision maintenant.
* Ne supprime pas une fonctionnalité importante simplement parce qu’elle n’est pas nécessaire pour le MVP.
* Construis une base suffisamment solide pour permettre l’évolution future.

==================================================

1. VISION DE BATCH CODE IA
    ==================================================

Batch Code IA est une entreprise technologique qui regroupe plusieurs activités sous une même marque.

La marque mère est :

BATCH CODE IA

Positionnement :

AI • SOFTWARE • AUTOMATION • EDUCATION

L’entreprise possède quatre grandes divisions :

1. BATCH AI
    * Agents d’intelligence artificielle
    * Copilotes IA
    * Assistants intelligents
    * Agents spécialisés pour les entreprises
    * Solutions IA personnalisées
2. BATCH SOFTWARE
    * Applications web
    * SaaS
    * Outils pour entreprises
    * Outils pour développeurs
    * APIs
    * Produits logiciels
3. BATCH AUTOMATION
    * Automatisation des processus
    * Workflows
    * Intégrations
    * Automatisation avec IA
    * Automatisation des tâches répétitives
    * Connexion entre différents services
4. BATCH ACADEMY
    * Formation Python
    * Formation Django
    * Formation IA
    * Formation DevOps
    * Formation automatisation
    * Formation programmation
    * Parcours professionnels
    * Projets pratiques

Architecture de marque :

BATCH CODE IA
│
├── Batch AI
│   ├── AI Agents
│   ├── AI Copilots
│   └── AI Solutions
│
├── Batch Software
│   ├── SaaS
│   ├── Applications
│   ├── Developer Tools
│   └── APIs
│
├── Batch Automation
│   ├── Workflow Automation
│   ├── Business Automation
│   └── AI Automation
│
└── Batch Academy
├── Programming
├── Python
├── Django
├── AI
├── DevOps
└── Automation

==================================================
2. OBJECTIF TECHNIQUE

Construire une plateforme web moderne capable d’évoluer progressivement vers un véritable écosystème technologique.

L’architecture doit permettre :

* site institutionnel
* catalogue de produits
* catalogue de formations
* comptes utilisateurs
* authentification
* espace client
* espace étudiant
* tableau de bord
* paiement
* abonnements
* gestion des formations
* gestion des logiciels
* gestion des agents IA
* automatisations
* API
* administration
* analytics
* notifications
* support
* blog/documentation
* système de rôles et permissions

L’architecture doit être modulaire.

Ne mets pas toute la logique dans un seul fichier ou une seule application.

==================================================
3. STACK TECHNIQUE

Avant de commencer, analyse le projet et choisis une stack moderne, stable et adaptée.

Si aucune stack n’est imposée, utilise de préférence :

BACKEND :

* Python
* Django
* Django REST Framework
* PostgreSQL

FRONTEND :

* React / Next.js si cela apporte une vraie valeur
    OU
* Django Templates si cela permet de garder le projet plus simple au départ.

Choisis UNE architecture principale et reste cohérent.

BASE DE DONNÉES :

* PostgreSQL en production
* migrations propres
* relations correctement normalisées
* index lorsque nécessaire

INFRASTRUCTURE :

* Docker
* Docker Compose pour le développement
* variables d’environnement
* environnement development / staging / production

VERSIONNEMENT :

* Git
* GitHub

CI/CD :

* prévoir une architecture compatible avec GitHub Actions

==================================================
4. ARCHITECTURE DU SITE

Créer au minimum les sections suivantes :

PUBLIC :

/
├── Accueil
├── À propos
├── AI
├── Software
├── Automation
├── Academy
├── Solutions
├── Pricing
├── Blog
├── Documentation
├── Contact
├── Login
└── Register

BATCH AI :

/ai/
/ai/agents/
/ai/copilots/
/ai/solutions/
/ai/[product]

BATCH SOFTWARE :

/software/
/software/products/
/software/[product]

BATCH AUTOMATION :

/automation/
/automation/workflows/
/automation/integrations/
/automation/solutions

BATCH ACADEMY :

/academy/
/academy/courses/
/academy/courses/[course]
/academy/learning-paths/
/academy/instructors

UTILISATEUR :

/dashboard/
/dashboard/profile
/dashboard/security
/dashboard/billing
/dashboard/orders
/dashboard/subscriptions
/dashboard/notifications

ÉTUDIANT :

/academy/dashboard
/academy/my-courses
/academy/progress
/academy/certificates

CLIENT :

/client/dashboard
/client/products
/client/subscriptions
/client/invoices
/client/support

ADMIN :

/admin/

==================================================
5. AUTHENTIFICATION

Créer un système complet d’authentification.

Prévoir :

* inscription
* connexion
* déconnexion
* email de vérification
* mot de passe oublié
* réinitialisation du mot de passe
* changement de mot de passe
* gestion du profil
* sessions
* sécurité
* protection CSRF
* permissions

Prévoir plusieurs rôles :

* Visitor
* User
* Student
* Customer
* Instructor
* Staff
* Admin
* SuperAdmin

Le système doit être conçu pour permettre l’ajout de rôles supplémentaires.

==================================================
6. BASE DE DONNÉES

Conçois la base de données avant de coder.

Prévoir au minimum les domaines suivants :

USER
PROFILE
ROLE
PERMISSION

PRODUCT
PRODUCT_CATEGORY
PRODUCT_FEATURE
PRODUCT_VERSION

COURSE
COURSE_CATEGORY
LESSON
MODULE
ENROLLMENT
PROGRESS
CERTIFICATE

ORDER
ORDER_ITEM
PAYMENT
INVOICE

SUBSCRIPTION
SUBSCRIPTION_PLAN

AI_AGENT
AI_MODEL
AI_PROVIDER
AI_AGENT_CONFIGURATION
AI_CONVERSATION
AI_MESSAGE
AI_USAGE

WORKFLOW
WORKFLOW_STEP
INTEGRATION
AUTOMATION_EXECUTION

NOTIFICATION
SUPPORT_TICKET
BLOG_POST
DOCUMENTATION_PAGE

Ne crée pas nécessairement toutes ces tables si l’analyse montre qu’une autre modélisation est meilleure.

Mais assure-toi que l’architecture permette ces fonctionnalités.

Documente les relations.

==================================================
7. BATCH AI

Créer une architecture permettant de proposer différents agents IA.

Exemple :

AI Agent
│
├── name
├── description
├── system_prompt
├── model
├── provider
├── tools
├── knowledge
├── configuration
├── status
└── permissions

Prévoir une architecture permettant de connecter différents fournisseurs de modèles IA.

Par exemple :

* OpenAI
* Anthropic
* autres fournisseurs compatibles

Ne couple pas toute l’application à un seul fournisseur.

Créer une abstraction AI Provider.

Exemple conceptuel :

AIProvider
├── OpenAIProvider
├── AnthropicProvider
└── FutureProvider

Prévoir également :

* conversations
* messages
* historique
* consommation
* limites
* coûts
* logs
* permissions
* outils utilisés par les agents

==================================================
8. BATCH SOFTWARE

Créer un catalogue de logiciels.

Chaque produit doit pouvoir avoir :

* nom
* slug
* description
* logo
* images
* fonctionnalités
* documentation
* prix
* plans
* version
* statut
* lien
* catégorie

Prévoir plusieurs types de produits :

* SaaS
* application web
* API
* outil développeur

Architecture extensible.

==================================================
9. BATCH AUTOMATION

Créer une architecture de workflow.

Exemple :

Workflow
↓
Trigger
↓
Step 1
↓
Step 2
↓
Condition
↓
Step 3
↓
Action finale

Prévoir :

* triggers
* actions
* conditions
* exécution
* historique
* logs
* erreurs
* retry
* statut
* intégrations

Créer une abstraction Integration.

Exemples :

* Email
* Webhook
* Slack
* Discord
* Google
* Microsoft
* CRM
* API externe

L’architecture doit permettre d’ajouter facilement une nouvelle intégration.

==================================================
10. BATCH ACADEMY

Créer une vraie plateforme de formation.

Structure :

Academy
│
├── Course
│   ├── Module
│   │   ├── Lesson
│   │   ├── Video
│   │   ├── Exercise
│   │   └── Quiz
│
├── Student
├── Enrollment
├── Progress
├── Certificate
└── Learning Path

Prévoir :

* inscription à une formation
* progression
* cours gratuits/payants
* vidéos
* documents
* exercices
* quiz
* projets
* certificats
* suivi de progression

==================================================
11. COMMERCE ET PAIEMENT

Prévoir un système permettant de vendre :

* formations
* logiciels
* abonnements
* services
* éventuellement agents IA

Créer :

Order
OrderItem
Payment
Invoice
Subscription
SubscriptionPlan

Prévoir Stripe comme solution de paiement si adaptée.

Ne jamais stocker directement les données sensibles des cartes bancaires.

Prévoir :

* paiement unique
* abonnement
* renouvellement
* annulation
* remboursement
* factures
* historique des paiements
* webhooks Stripe

==================================================
12. ESPACE CLIENT

Créer un dashboard client professionnel.

Le client doit pouvoir voir :

* ses produits
* ses formations
* ses abonnements
* ses factures
* ses paiements
* ses agents IA
* ses automatisations
* son utilisation
* ses tickets support

==================================================
13. ADMINISTRATION

Créer une administration complète.

L’administrateur doit pouvoir gérer :

* utilisateurs
* rôles
* produits
* formations
* cours
* agents IA
* modèles IA
* workflows
* intégrations
* commandes
* paiements
* abonnements
* factures
* certificats
* blog
* documentation
* support
* notifications

L’administration doit être sécurisée.

==================================================
14. API

Prévoir une API REST propre.

Organiser les endpoints par domaine :

/api/v1/auth/
/api/v1/users/
/api/v1/products/
/api/v1/courses/
/api/v1/orders/
/api/v1/payments/
/api/v1/subscriptions/
/api/v1/agents/
/api/v1/automation/
/api/v1/notifications/

Prévoir :

* authentication
* permissions
* pagination
* filtering
* validation
* error handling
* versioning

==================================================
15. SÉCURITÉ

La sécurité est obligatoire.

Prévoir :

* gestion sécurisée des secrets
* variables d’environnement
* CSRF
* XSS
* SQL injection protection
* permissions
* rate limiting
* validation des entrées
* gestion sécurisée des fichiers
* logs
* audit logs
* sécurité des webhooks
* protection API
* sécurité des comptes administrateurs

Ne jamais mettre :

* API keys
* secrets
* passwords
* tokens

directement dans le code.

==================================================
16. SEO

Prévoir dès le départ :

* URLs propres
* slugs
* metadata
* Open Graph
* sitemap
* robots.txt
* canonical URLs
* données structurées lorsque pertinentes
* bonnes performances
* pages indexables

Le site doit être conçu pour être référencé sur Google.

==================================================
17. UX/UI

Créer une identité visuelle technologique, moderne et professionnelle.

La marque doit donner l’impression d’une entreprise spécialisée dans :

AI
Software
Automation
Education

Design :

* moderne
* minimaliste
* professionnel
* responsive
* mobile-first
* accessible
* cohérent

Créer un design system réutilisable :

* couleurs
* typographie
* boutons
* cartes
* formulaires
* navigation
* tableaux
* badges
* modales
* notifications

Les quatre divisions doivent avoir une identité cohérente tout en étant facilement différenciables.

==================================================
18. ARCHITECTURE DU CODE

Le code doit être :

* modulaire
* maintenable
* testable
* documenté
* extensible

Séparer clairement :

* models
* views
* serializers
* services
* repositories si nécessaires
* permissions
* utilities
* tasks
* integrations
* API

Ne pas mettre toute la logique métier dans les views.

Créer une couche services lorsque nécessaire.

==================================================
19. TESTS

Prévoir des tests pour :

* modèles
* authentification
* permissions
* commandes
* paiements
* abonnements
* formations
* progression
* agents IA
* workflows
* API

Créer :

* unit tests
* integration tests
* API tests

Les fonctionnalités importantes doivent être testées.

==================================================
20. ASYNCHRONE / TÂCHES

Prévoir une architecture pour les tâches asynchrones.

Utiliser par exemple :

Celery + Redis

pour :

* emails
* génération de documents
* traitements IA
* workflows
* notifications
* tâches longues
* synchronisations
* traitements programmés

Ne bloque pas les requêtes HTTP avec des traitements longs.

==================================================
21. OBSERVABILITÉ

Prévoir :

* logging
* erreurs
* audit logs
* monitoring
* métriques
* health checks

Créer au minimum :

/health/
/api/health/

==================================================
22. DOCUMENTATION

Créer une documentation complète du projet.

Prévoir :

README.md

Architecture :

docs/
├── architecture.md
├── database.md
├── authentication.md
├── api.md
├── ai.md
├── automation.md
├── academy.md
├── payments.md
├── deployment.md
└── security.md

Documenter les décisions importantes.

==================================================
23. ENVIRONNEMENTS

Prévoir :

.env.example

avec par exemple :

DATABASE_URL=
SECRET_KEY=
DEBUG=
ALLOWED_HOSTS=

AI_PROVIDER_API_KEY=
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=

REDIS_URL=

etc.

Ne jamais créer de vrai secret dans Git.

==================================================
24. DOCKER

Prévoir :

Dockerfile
docker-compose.yml

Services possibles :

* web
* db
* redis
* worker
* frontend si nécessaire

Le projet doit pouvoir être lancé localement facilement.

==================================================
25. CI/CD

Prévoir une architecture GitHub Actions.

Pipeline :

git push
↓
tests
↓
lint
↓
security checks
↓
build
↓
deployment

Créer les fichiers nécessaires mais ne pas inventer de credentials.

==================================================
26. PERFORMANCE

Prévoir dès le départ :

* database indexes
* caching
* pagination
* lazy loading
* optimisation des requêtes
* select_related / prefetch_related lorsque pertinent
* tâches asynchrones
* compression
* optimisation des images

Éviter les N+1 queries.

==================================================
27. PLAN DE DÉVELOPPEMENT

Avant de coder :

1. analyser les besoins
2. proposer l’architecture
3. identifier les modules
4. concevoir la base de données
5. identifier les dépendances
6. identifier les risques
7. choisir la stack
8. créer l’arborescence
9. puis seulement commencer l’implémentation.

Après cette analyse, implémente le projet de manière cohérente.

Ne t’arrête pas après avoir créé uniquement :

* la homepage
* l’authentification
* quelques modèles

Le résultat doit constituer une fondation complète.

==================================================
28. ORDRE D’IMPLÉMENTATION

Utilise cet ordre :

PHASE 1
Architecture générale

PHASE 2
Configuration + Docker + PostgreSQL

PHASE 3
Authentication + User + Roles

PHASE 4
Design system + Layout global

PHASE 5
Batch Software

PHASE 6
Batch Academy

PHASE 7
Commerce + Orders + Payments

PHASE 8
Batch AI

PHASE 9
Batch Automation

PHASE 10
Customer Dashboard

PHASE 11
Admin

PHASE 12
API

PHASE 13
Notifications + background jobs

PHASE 14
Tests

PHASE 15
Security

PHASE 16
SEO + performance

PHASE 17
Documentation

PHASE 18
CI/CD + deployment preparation

À chaque phase, vérifie que ce qui a été créé reste compatible avec les phases suivantes.

==================================================
29. RÈGLE IMPORTANTE POUR LES DÉCISIONS

Si tu rencontres une décision technique ambiguë :

1. analyse les conséquences futures
2. choisis l’option la plus évolutive
3. documente la décision
4. continue le développement

Ne demande pas systématiquement une confirmation pour chaque petite décision.

Cependant, si une décision modifie radicalement le produit ou nécessite une information que seul le propriétaire du projet peut connaître, arrête-toi et pose une question claire.

==================================================
30. RÉSULTAT ATTENDU

À la fin, je veux obtenir une plateforme qui ressemble à une véritable entreprise technologique et non à un simple site vitrine.

L’architecture finale doit pouvoir évoluer vers :

BATCH CODE IA
│
├── Batch AI
│   ├── Agents
│   ├── Copilots
│   └── AI Platform
│
├── Batch Software
│   ├── SaaS
│   ├── Applications
│   └── Developer Tools
│
├── Batch Automation
│   ├── Workflows
│   ├── Integrations
│   └── AI Automation
│
└── Batch Academy
├── Programming
├── AI
├── DevOps
└── Automation

Le système doit être conçu comme une plateforme pouvant accueillir de nouveaux produits, formations, agents IA et services sans devoir refaire l’architecture.

==================================================
31. LIVRABLE FINAL

À la fin du développement, fournir :

1. arborescence complète du projet
2. code fonctionnel
3. modèles de base de données
4. migrations
5. API
6. authentification
7. dashboards
8. administration
9. système de paiement
10. système de formations
11. architecture AI
12. architecture automation
13. tests
14. Docker
15. variables d’environnement
16. documentation
17. README
18. instructions d’installation
19. instructions de lancement local
20. préparation au déploiement

Avant de terminer, effectuer un audit du projet :

* imports
* routes
* modèles
* migrations
* permissions
* sécurité
* API
* frontend
* responsive design
* tests
* variables d’environnement
* Docker
* dépendances
* erreurs potentielles

Corriger les problèmes détectés.

IMPORTANT FINAL :

Ne construis pas seulement ce qui est visible sur la homepage.

Construis l’architecture complète qui permettra à Batch Code IA de devenir progressivement une véritable entreprise technologique regroupant :

AI + Software + Automation + Education.
```
