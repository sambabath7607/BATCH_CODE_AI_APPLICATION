# Rapport d'audit final (section 31)

> 11 novembre 2026 — copie locale du Bureau. Rien n'a été envoyé sur le serveur ni sur GitHub.

| Contrôle | Résultat | Comment |
|---|---|---|
| Imports | ✅ | `ruff check .` : aucune erreur (imports inutilisés, noms indéfinis, syntaxe) |
| Routes | ✅ | Toutes les adresses du cahier (§4) existent ; pages principales testées (200) sur le serveur local et dans les tests |
| Modèles et migrations | ✅ | `makemigrations --check` : aucune migration manquante ; `migrate` appliqué sur la base locale |
| Permissions | ✅ | Données d'un compte invisibles pour les autres (pages, API, factures, conversations, workflows, tickets) : testé |
| Sécurité | ✅ | `check --deploy` en réglages de production : aucun avertissement ; `bandit` (gravité haute) : rien ; `pip-audit` : aucune vulnérabilité connue |
| API | ✅ | 17 tests API v1 + ancienne API mobile inchangée |
| Frontend et responsive | ✅ | Pages vérifiées dans le navigateur à 375 px (téléphone) et en largeur ordinateur |
| Tests | ✅ | **537 tests réussis** (398 anciens + 139 nouveaux) |
| Variables d'environnement | ✅ | `.env.example` complet, sans vrai secret |
| Docker | ✅ | Image construite, conteneur lancé : `/health/` → `ok`, `/pricing/` → 200 |
| Dépendances | ✅ | `requirements.txt` (+ `celery`, `redis`), `requirements-dev.txt` (ruff, bandit, pip-audit) |
| Agent de suivi (dernier passage) | ✅ | 1 oubli signalé (variables manquantes dans `.env.example`) : corrigé |

## Problèmes trouvés pendant l'audit et corrigés

| Problème | Correction |
|---|---|
| Faille XSS : les données structurées (JSON-LD) n'échappaient pas `<` (un nom de produit contenant `</script>` pouvait injecter du code) | Échappement corrigé dans `core/templatetags/seo_platform.py` + test `JsonLdSafetyTests` |
| Page de documentation trop large sur téléphone (bloc de code) | `min-width: 0` sur les colonnes de grille (`static/css/design-system.css`) |
| Le serveur local lancé depuis le dossier Documents chargeait l'ancien code | `Documents/.claude/launch.json` démarre désormais depuis le dossier du Bureau |
| Avertissements HSTS (sous-domaines, préchargement) | Réglables (`DJANGO_HSTS_SUBDOMAINS`, `DJANGO_HSTS_PRELOAD`), désactivés par défaut : décision du propriétaire |
| Variables `ADMINS`, `METRICS_TOKEN`, `REQUIRE_STAFF_2FA`, `API_THROTTLE_*` absentes de `.env.example` | Ajoutées |

## Reste à la décision du propriétaire (non modifié)

- Fichiers parasites à la racine : `edfghj.java` et `sdfghj.java` (à supprimer si vous êtes d'accord).
- Prix des forfaits et des plans : propositions à valider dans l'administration.
- Paiement Stripe réel en mode test, appel réel à Claude : demandent vos clés (non testés ici).
- Mise en ligne : voir `docs/deployment.md`.
