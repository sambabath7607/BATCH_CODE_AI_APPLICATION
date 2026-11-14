# Décisions d'architecture

Chaque décision : le contexte, le choix, la raison. Règle de la section 29 : choisir l'option la plus évolutive, la documenter, continuer.

| N° | Décision | Pourquoi |
|---|---|---|
| D1 | **Faire évoluer le projet existant**, pas repartir de zéro | 398 tests, paiements, formations et SEO déjà en production ; repartir de zéro ferait perdre des mois |
| D2 | **Gabarits Django + DRF**, pas de Next.js | Une seule architecture (section 3) ; l'API v1 permettra une application React plus tard sans rien refaire |
| D3 | **Nouvelles applications à côté de l'existant** (`catalog`, `agents`, `automation`, `billing`, `solutions`, `support`, `content`, `dashboard`, `academy`, `core`) | Modularité (section 2) et aucun risque pour les ventes de formations |
| D4 | **Rôle principal + rôles supplémentaires** : `User.role` garde un rôle principal (8 choix) ; le modèle `Role` permet d'en ajouter sans code, chacun relié à un groupe de permissions Django | Compatible avec tout le code existant (`is_instructor`, `is_platform_admin`) et extensible (section 5) |
| D5 | « Visitor » = visiteur non connecté (pas de ligne en base) ; « Customer » est ajouté automatiquement au premier paiement | Un visiteur n'a pas de compte ; un client est défini par un achat |
| D6 | **Deux niveaux de commandes** : `marketplace.Order` reste celle des formations (professeur choisi, commission, Stripe Connect) ; `billing.Order` est générique (objet vendu par type + id) | Les formations ont des règles propres déjà testées ; le reste du catalogue grandit sans toucher à ces règles |
| D7 | **`billing.Payment` et `billing.Invoice` reçoivent tous les paiements**, formations comprises | Un seul historique des paiements, un seul tableau des revenus (objectif 10 000 $/mois) |
| D8 | **Un seul webhook Stripe** (`/paiement/webhook/`, déjà connu de Stripe) qui distribue selon `metadata.kind` | Pas de deuxième secret ni de reconfiguration chez Stripe |
| D9 | **Abstraction `AIProvider`** avec registre (`anthropic`, `openai`, `openai_compatible`, `fake`) ; la base ne garde que le **nom** de la variable d'environnement de la clé | Aucun couplage à un fournisseur (section 7) et aucun secret en base |
| D10 | `ai_engine` (assistant des leçons) est conservé tel quel ; les nouveaux agents passent par `agents` | Ne pas casser l'assistant existant ; migration possible plus tard |
| D11 | Appels OpenAI par HTTP (`requests`), sans nouveau paquet | Moins de dépendances ; tout fournisseur « compatible OpenAI » fonctionne avec la même classe |
| D12 | **Moteur de workflows maison** (étapes ordonnées, conditions simples, nouvelles tentatives) avec **registre d'intégrations** | Suffisant pour démarrer, testable, extensible ; une intégration = une classe |
| D13 | **Celery + Redis**, mais exécution immédiate (`task_always_eager`) quand `REDIS_URL` est vide | Le serveur actuel (512 Mo) ne peut pas faire tourner Redis ; le même code marche avec ou sans |
| D14 | **Environnements par `DJANGO_ENV`** (development, staging, production) dans un seul `settings.py` | Un fichier lisible ; les différences viennent des variables d'environnement |
| D15 | Adresses en anglais demandées par le cahier (`/ai/`, `/software/`, `/automation/`, `/academy/`, `/pricing/`, `/dashboard/`, `/client/`) ; les adresses françaises existantes restent (pas de lien cassé) | Respect de la section 4 et du référencement déjà acquis |
| D16 | `/academy/courses/`, `/academy/courses/<cours>/`, `/academy/learning-paths/` et `/academy/my-courses/` **redirigent (301)** vers les pages existantes (`/formations/`, `/cours/<cours>/`, `/parcours/`, `/mes-cours/`) ; `/academy/courses/?piste=python` affiche une page de piste | Une seule adresse par contenu pour Google, aucun lien existant cassé |
| D17 | Les prix des forfaits et plans de départ sont des **propositions à valider** par le propriétaire, modifiables dans l'administration | Seul le propriétaire connaît ses prix (section 29) |
| D18 | Lint de la CI sur les erreurs graves (`ruff` : syntaxe, noms indéfinis, imports) | L'ancien code n'est pas au format ; on bloque les vraies erreurs sans tout réécrire |
| D19 | Un abonnement « Academy tout inclus » (`grants_academy`) donne accès à tous les cours publiés, par le même mécanisme que l'abonnement « Notions de base » (inscriptions `via_membership`) | Revenu récurrent sans dupliquer la logique d'accès |
