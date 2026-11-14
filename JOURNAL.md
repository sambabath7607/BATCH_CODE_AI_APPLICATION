# Journal — chantier BATCH CODE IA (copie locale du Bureau)

Travail **en local uniquement**. Le site en ligne, le serveur et GitHub ne sont pas touchés.
Avancement détaillé : [SUIVI.md](SUIVI.md) (`python tools/suivi.py`).

| Date | Étape | Ce qui a été fait |
|---|---|---|
| 11 nov. 2026 | Démarrage | Cahier des charges copié dans `docs/CAHIER_DES_CHARGES.md` ; liste de suivi de 124 points ; agent de suivi (`.claude/agents/suivi-projet.md`) + rappel automatique (crochet Stop) ; 398 tests existants : tous passent |
| 11 nov. 2026 | Phase 1 | Analyse, architecture, base de données, décisions (`docs/`) ; arbre de marque dans `core/divisions.py` ; 10 nouvelles applications créées |
| 11 nov. 2026 | Phase 2 | Environnements (DJANGO_ENV), `.env.example` complet, Dockerfile + docker-compose (web, PostgreSQL, Redis, worker, beat), Celery (exécution immédiate sans Redis), cache, journaux avec identifiant de requête |
| 11 nov. 2026 | Phase 3 | 8 rôles (Visitor → SuperAdmin) + rôles supplémentaires sans code (modèle `Role` + groupes de permissions), profil (entreprise, téléphone…), changement de mot de passe, permissions réutilisables |
| 11 nov. 2026 | Phase 4 | Design system (`static/css/design-system.css`, page `/design-system/`), menu AI / Software / Automation / Academy / Solutions / Tarifs / Blog / Documentation, menu téléphone, lien d'évitement, section « quatre divisions » sur l'accueil |
| 11 nov. 2026 | Phase 5 | Batch Software : catalogue (produits, catégories, fonctionnalités, versions, images), pages `/software/`, `/software/products/`, `/software/<produit>/`, données structurées |
| 11 nov. 2026 | Phase 6 | Batch Academy : `/academy/` (pistes Programming, Python, Django, AI, DevOps, Automation), professeurs, espace étudiant (tableau de bord, progression, certificats) ; anciennes adresses conservées (redirections 301) |
| 11 nov. 2026 | Phase 7 | Commerce : commandes génériques, registre de TOUS les paiements Stripe, factures PDF numérotées, abonnements (création, renouvellement, annulation, reprise), remboursements, webhooks signés et idempotents, rôle Client automatique, Academy tout inclus ; forfaits de services avec acompte, demandes de devis, pages /pricing/ et /solutions/ |
| 11 nov. 2026 | Phase 8 | Batch AI : fournisseurs Anthropic (SDK officiel, claude-opus-5-5 par défaut), OpenAI, compatible OpenAI, factice ; agents (prompt, outils, connaissances, configuration, accès), conversations, limites, coûts, journaux ; pages /ai/ et discussion avec un agent |
| 11 nov. 2026 | Phase 9 | Batch Automation : workflows (manuel, planifié, webhook signé, événement), conditions, actions, nouvelles tentatives, journaux ; intégrations Courriel, Webhook, API, Slack, Discord, Google, Microsoft, CRM ; protection SSRF ; secrets chiffrés |
| 11 nov. 2026 | Contrôle | Agent de suivi passé sur les phases 1 à 9 : 2 oublis trouvés dans la liste (analytics, observabilité), ajoutés en P11.4 et P18.5 |
| 11 nov. 2026 | Phase 10 | Espaces /dashboard/ et /client/ (produits, formations, abonnements, factures, paiements, agents, automatisations, usage, tickets) ; support par tickets |
| 11 nov. 2026 | Phase 11 | Administration complète (blog, documentation, certificats, journal d'audit en lecture seule, actions de l'administration copiées dans l'audit) ; tableau « Revenus et analytics » avec l'objectif de 10 000 $/mois |
| 11 nov. 2026 | Phases 12 à 18 | API v1 ; tâches de fond ; 516+ tests ; sécurité (2FA obligatoire pour l'administration, faille XSS du JSON-LD trouvée et corrigée) ; SEO (sitemap, image de partage 1200×630, données structurées) ; blog, documentation, guides `docs/` ; santé, métriques, erreurs par courriel ; CI GitHub Actions |
| 11 nov. 2026 | Reste | Audit final (A.1 à A.7) : pas encore fait (limite d'utilisation atteinte) |
| 11 nov. 2026 | Audit final | 537 tests réussis ; migrations, lint, sécurité (check --deploy, bandit, pip-audit) OK ; image Docker construite et lancée ; pages vérifiées sur téléphone et ordinateur ; agent de suivi : 1 oubli (.env.example) corrigé ; chantier terminé (128/128) |
| 13 nov. 2026 | Phase 19 | Nouvelle direction artistique (docs/CAHIER_DESIGN.md → docs/design.md) : palette sombre à un seul accent bleu, police Inter, header AI/Software/Automation/Academy/Solutions/Tarifs, nouvel accueil, pages des 4 divisions, cartes (agent, produit, workflow, cours), espace étudiant avec barre latérale, footer 4 colonnes, page /design-system/. Mesuré : 230 mesures (23 pages × 5 largeurs × 2 thèmes), 0 défaut (docs/rapport_design.md). 537 tests OK. Corrigé pendant l'audit : icônes géantes, accolade CSS manquante, menu mobile coupé, petits liens, 16 couleurs de l'ancienne palette, animation 400 ms, pagination recopiée ; widgets Progression et Projets ajoutés |
| 13 nov. 2026 | Nettoyage | Fichier vide `edfghj.java` supprimé à la demande du propriétaire puis `sdfghj.java` |
| 13 nov. 2026 | Git | Tout le travail enregistré sur la branche `plateforme-batch-code-ia` (commit f45a8f6), en local, rien envoyé sur GitHub |
| 13 nov. 2026 | Correctifs | Style : adresses des CSS versionnées (?v=20) pour que le navigateur n'utilise plus l'ancien style gardé en mémoire ; menu du compte limité à la hauteur de l'écran, défilement interne, « Déconnexion » toujours visible |
