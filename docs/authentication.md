# Authentification, comptes et rôles

> Section 5 du cahier des charges. Code : `accounts/` (modèles, vues, sécurité, rôles), `api/auth.py` (jetons).

## Parcours

| Besoin | Adresse | Détail |
|---|---|---|
| Inscription | `/compte/inscription/` (API : `POST /api/v1/auth/register/`) | Limite par adresse IP ; courriel de vérification envoyé |
| Connexion | `/compte/login/` (API : `POST /api/v1/auth/login/`) | Blocage temporaire après trop d'échecs ; 2FA si activée ; Google / GitHub en option |
| Déconnexion | formulaire POST du menu (API : `POST /api/v1/auth/logout/`) | Le jeton d'API est supprimé |
| Vérification du courriel | lien reçu par courriel (valable 3 jours) | Exigée en production pour acheter et publier |
| Mot de passe oublié / réinitialisation | `/compte/password_reset/` | Limites par IP et par courriel ; réponse identique que le compte existe ou non |
| Changement de mot de passe | `/compte/password_change/` | Lien depuis Profil et Sécurité |
| Profil | `/compte/profil/` | Nom, présentation, entreprise, poste, téléphone, pays, site, photo (vérifiée et réduite) |
| Sécurité | `/compte/securite/` | Double authentification (TOTP), comptes liés, courriel |
| Données personnelles | `/compte/mes-donnees/`, `/compte/supprimer/` | Export JSON et suppression du compte |

Sessions : cookies `HttpOnly`, `SameSite=Lax`, `Secure` en production. Protection CSRF sur tous les formulaires.

## Rôles

| Rôle | Qui | Comment il est donné |
|---|---|---|
| Visitor | visiteur non connecté | — |
| User | tout compte | automatique (rôle impliqué par tous les autres) |
| Student | apprenant | rôle principal par défaut à l'inscription |
| Customer | client payant | **ajouté automatiquement au premier paiement** (`billing.services.become_customer`) |
| Instructor | professeur | inscription professeur (si activée) ou administration |
| Staff | équipe (support, devis, contenu) | administration, par un superutilisateur |
| Admin | gestion de la plateforme | administration, par un superutilisateur |
| SuperAdmin | superutilisateur Django | `python manage.py createsuperuser` |

- **Rôle principal** : champ `User.role`. **Rôles supplémentaires** : `User.extra_roles` (modèle `Role`), cumulables.
- **Ajouter un rôle sans code** : administration → Comptes et rôles → Rôles → Ajouter ; un groupe de permissions est créé avec lui.
- **Permissions** : chaque rôle a un groupe Django ; les droits par défaut de Staff et Admin sont dans `accounts/roles.py`
  (`DEFAULT_PERMISSIONS`) et sont réappliqués après chaque `migrate`.
- **Dans le code** : `user.has_role("staff")`, décorateur `@role_required("customer")`, permission DRF `HasRole.for_roles("staff")`,
  `IsOwner` pour les objets d'un compte.

## API

Jeton Bearer : `Authorization: Bearer <jeton>`. Seule l'empreinte SHA-256 du jeton est stockée. Voir `docs/api.md`.
