# Cahier des charges — direction artistique de BATCH CODE IA

> Texte fourni par le propriétaire le 13 novembre 2026 (copie fidèle).

```text
PROMPT — DIRECTION ARTISTIQUE ET STYLE UI DE BATCH CODE IA

Tu dois concevoir l'identité visuelle et l'interface utilisateur de BATCH CODE IA.

IMPORTANT :
Les sites HubSpot, Red Hat, GitHub et Microsoft sont uniquement des
RÉFÉRENCES D'ARCHITECTURE, de hiérarchie visuelle et d'expérience utilisateur.

NE COPIE PAS leurs designs, leurs logos, leurs couleurs, leurs textes ou
leurs composants.

Batch Code IA doit avoir sa propre identité visuelle.

==================================================
1. IDENTITÉ DE MARQUE
==================================================

Nom :
BATCH CODE IA

Positionnement :
AI • SOFTWARE • AUTOMATION • EDUCATION

La marque doit communiquer :

- intelligence artificielle
- technologie
- innovation
- puissance
- simplicité
- fiabilité
- professionnalisme
- modernité
- expertise

Le résultat doit donner l'impression d'une véritable entreprise
technologique internationale, et non d'un simple site de formation.

Style recherché :

PROFESSIONNEL
MODERNE
TECHNOLOGIQUE
PREMIUM
MINIMALISTE
INTELLIGENT
ÉLÉGANT
FUTURISTE MAIS SOBRE

Éviter absolument :

- design amateur
- surcharge visuelle
- trop de couleurs
- effets néon excessifs
- gradients utilisés partout
- animations inutiles
- interface ressemblant à un template générique
- aspect "site de crypto"
- aspect "site de gaming"
- aspect "startup IA cliché"

==================================================
2. STRUCTURE VISUELLE
==================================================

Le site doit avoir une structure claire.

HEADER :

Logo BATCH CODE IA

Navigation principale :

AI
Software
Automation
Academy
Solutions
Pricing

À droite :

Documentation
Login
Get Started

Sur mobile :

menu hamburger propre et moderne.

Le header doit rester simple et professionnel.

==================================================
3. HERO SECTION
==================================================

La page d'accueil doit immédiatement expliquer ce que fait Batch Code IA.

Exemple de hiérarchie :

BATCH CODE IA

AI • SOFTWARE • AUTOMATION • EDUCATION

"Build smarter. Automate everything."

ou une formulation originale plus pertinente.

Le hero doit contenir :

- titre fort
- sous-titre clair
- CTA principal
- CTA secondaire
- élément visuel technologique

CTA principal :

Get Started

CTA secondaire :

Explore our solutions

Ne pas surcharger le hero.

==================================================
4. VISUALISATION DES 4 ACTIVITÉS
==================================================

Présenter clairement les quatre divisions :

BATCH AI
Agents et solutions d'intelligence artificielle.

BATCH SOFTWARE
Applications, SaaS et outils logiciels.

BATCH AUTOMATION
Workflows, intégrations et automatisation.

BATCH ACADEMY
Programmation, IA, DevOps et formation.

Chaque division doit avoir :

- une carte
- une icône
- un titre
- une courte description
- un lien

Les quatre cartes doivent être visuellement cohérentes.

==================================================
5. STYLE DES CARTES
==================================================

Utiliser des cartes modernes avec :

- bordures fines
- coins légèrement arrondis
- espaces généreux
- typographie claire
- micro-interactions
- hover subtil

Au survol :

- légère élévation
- changement subtil de bordure
- déplacement très léger
- transition fluide

Éviter les effets exagérés.

==================================================
6. COULEURS
==================================================

Créer une palette professionnelle.

Couleur dominante :

Noir / très sombre ou bleu nuit.

Couleurs secondaires :

blanc
gris clair
gris foncé

Accent technologique :

une couleur distinctive utilisée avec parcimonie.

Exemples possibles :

- bleu électrique
- violet technologique
- cyan
- vert moderne

Choisir UNE couleur d'accent principale.

Ne pas utiliser cinq couleurs d'accent différentes.

Créer des variables CSS :

--background
--foreground
--primary
--primary-hover
--secondary
--muted
--border
--card
--accent

La palette doit être cohérente sur tout le site.

==================================================
7. TYPOGRAPHIE
==================================================

Utiliser une police moderne et professionnelle.

Le texte doit être très lisible.

Hiérarchie :

H1 :
très grand, puissant et court.

H2 :
fort mais plus compact.

H3 :
clair.

Body :
lisible et confortable.

Utiliser une typographie sans-serif moderne.

Éviter les polices trop décoratives.

==================================================
8. NAVIGATION
==================================================

La navigation doit permettre de comprendre immédiatement
l'écosystème Batch Code IA.

Exemple :

AI
  → Agents
  → Copilots
  → AI Solutions

Software
  → SaaS
  → Applications
  → Developer Tools

Automation
  → Workflows
  → Integrations
  → AI Automation

Academy
  → Courses
  → Learning Paths
  → Certifications

Utiliser des mega-menus uniquement lorsqu'ils améliorent réellement
la navigation.

==================================================
9. PAGE BATCH AI
==================================================

Créer une expérience visuelle différente de la homepage mais
appartenant à la même marque.

Hero :

"AI that works for you."

Présenter :

- AI Agents
- AI Copilots
- AI Solutions
- AI Platform

Afficher des exemples d'agents sous forme de cartes.

Chaque agent doit pouvoir avoir :

- nom
- description
- capacité
- statut
- bouton Try / Learn More

==================================================
10. PAGE BATCH SOFTWARE
==================================================

Présenter Batch Software comme une véritable plateforme de produits.

Créer un catalogue moderne.

Chaque produit :

Logo
Nom
Description
Fonctionnalités
Pricing
CTA

Utiliser une présentation proche d'un catalogue SaaS professionnel.

==================================================
11. PAGE BATCH AUTOMATION
==================================================

Cette section doit être plus visuelle.

Montrer des workflows sous forme de schémas :

TRIGGER
   ↓
ACTION
   ↓
CONDITION
   ↓
AI AGENT
   ↓
RESULT

Les workflows doivent être représentés de manière simple,
compréhensible et élégante.

Ajouter des exemples d'automatisation.

==================================================
12. PAGE BATCH ACADEMY
==================================================

La Academy doit ressembler à une plateforme éducative moderne.

Afficher :

Courses
Learning Paths
Projects
Certificates
Progress

Créer :

- cartes de cours
- niveau
- durée
- progression
- prix
- instructor
- CTA

L'espace étudiant doit être différent du site marketing.

Dashboard étudiant :

Sidebar
   ├── Dashboard
   ├── My Courses
   ├── Progress
   ├── Projects
   ├── Certificates
   └── Settings

==================================================
13. DASHBOARD
==================================================

Les dashboards doivent avoir un design SaaS professionnel.

Sidebar à gauche.

Header en haut.

Contenu au centre.

Exemples de widgets :

Usage
Projects
AI Agents
Automations
Subscriptions
Courses
Progress

Utiliser des graphiques uniquement lorsqu'ils apportent
une vraie information.

==================================================
14. ANIMATIONS
==================================================

Les animations doivent être SUBTILES.

Utiliser :

- fade
- slide léger
- hover
- scale très léger
- transitions de 150–300ms

Utiliser éventuellement Framer Motion si React/Next.js est utilisé.

Éviter :

- animations permanentes
- éléments qui sautent
- effets flashy
- parallaxe excessive
- loading inutile

L'animation doit donner une impression de qualité,
pas attirer constamment l'attention.

==================================================
15. RESPONSIVE DESIGN
==================================================

Le site doit être pensé MOBILE-FIRST.

Tester au minimum :

Mobile
Tablet
Laptop
Desktop
Large Desktop

Aucun élément ne doit :

- dépasser de l'écran
- provoquer de scroll horizontal
- devenir illisible
- avoir des boutons trop petits

Le menu mobile doit être complètement fonctionnel.

==================================================
16. ACCESSIBILITÉ
==================================================

Respecter :

- contraste suffisant
- navigation clavier
- labels des formulaires
- alt text
- focus visible
- boutons accessibles
- structure HTML sémantique

==================================================
17. DESIGN SYSTEM
==================================================

Créer un design system réutilisable.

Créer des composants :

Button
Card
Badge
Input
Select
Modal
Dropdown
Navbar
Sidebar
Footer
Tabs
Accordion
Toast
Alert
Table
Pagination
PricingCard
ProductCard
CourseCard
AgentCard
WorkflowCard

Ne pas recréer le même composant plusieurs fois.

==================================================
18. FOOTER
==================================================

Footer professionnel.

Colonnes :

BATCH CODE IA

AI
Software
Automation
Academy

Company
About
Careers
Contact

Resources
Documentation
Blog
Help Center

Legal
Privacy
Terms
Security

Social links.

Ajouter :

© Batch Code IA

==================================================
19. EXPÉRIENCE GLOBALE
==================================================

Quand un utilisateur arrive sur Batch Code IA, il doit comprendre
en quelques secondes :

1. ce qu'est Batch Code IA
2. ce que l'entreprise propose
3. les quatre grandes activités
4. comment commencer
5. comment accéder aux produits ou formations

Le site doit donner une sensation de :

"plateforme technologique complète"

et non :

"site vitrine avec quelques pages".

==================================================
20. RÈGLE FINALE
==================================================

Construis une identité visuelle originale pour Batch Code IA.

Utilise HubSpot, Red Hat, GitHub et Microsoft uniquement comme
références de niveau professionnel, de structure et d'expérience.

Ne copie aucune identité visuelle existante.

Le résultat final doit être reconnaissable comme :

BATCH CODE IA

et doit pouvoir évoluer pendant plusieurs années sans devoir
changer complètement le design.

Avant d'implémenter :

1. définir le design system
2. définir la palette
3. définir la typographie
4. définir les composants
5. définir la navigation
6. définir les layouts
7. puis implémenter.

Toutes les pages doivent utiliser le même design system.
```
