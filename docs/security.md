# Sécurité

> Section 15 du cahier des charges. Chaque mesure indique où elle se trouve dans le code et quel test la vérifie.

## Secrets

| Règle | Où |
|---|---|
| Aucun secret dans le code ni dans Git : tout vient des variables d'environnement (`.env`, jamais versionné) | `config/settings.py`, `.gitignore`, `.env.example` (valeurs factices) |
| La production refuse de démarrer sans `DJANGO_SECRET_KEY` | `config/settings.py` (staging et production) |
| Fournisseurs IA : la base garde le **nom** de la variable (`ANTHROPIC_API_KEY`…), jamais la clé | `agents/models.py` (`AIProvider.api_key_env`) |
| Intégrations des clients : secrets **chiffrés** (Fernet, clé dérivée de `SECRET_KEY`), jamais réaffichés | `automation/models.py` (`Integration.set_secret`) |
| Jetons de l'API : seule l'empreinte SHA-256 est stockée | `api/models.py` |
| Cartes bancaires : jamais vues ni stockées (Stripe Checkout) | `billing/services.py`, `docs/payments.md` |
| Test automatique : aucun motif de clé (Stripe, Anthropic, AWS, clé privée) dans le dépôt | `tests/test_platform_pages.py::test_no_hardcoded_secrets_in_code` |

## Attaques web courantes

| Risque | Protection |
|---|---|
| CSRF | Middleware CSRF de Django sur tous les formulaires ; l'API par jeton Bearer n'utilise pas de cookie. Seuls les webhooks sont exemptés, et ils sont signés |
| XSS | Gabarits Django (échappement automatique) ; JSON-LD échappé (`core/templatetags/seo_platform.py`) ; messages des agents affichés en texte (`textContent`) ; blog et documentation en Markdown rendu sans HTML brut |
| Injection SQL | ORM Django uniquement (requêtes paramétrées), aucune requête SQL écrite à la main dans les nouveaux modules |
| Validation des entrées | Formulaires Django et sérialiseurs DRF ; longueurs maximales ; JSON des workflows validé (`automation/forms.py`) |
| SSRF (appels sortants des automatisations) | Adresses privées, locales, de métadonnées et identifiants dans l'URL refusés ; pas de redirection suivie ; délai maximal (`automation/integrations/http.py`) |
| Clickjacking | `X-Frame-Options: DENY` |
| Fuite par en-têtes | `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`, `X-Content-Type-Options` |

## Limitation du débit

| Quoi | Limite par défaut (réglable dans `.env`) |
|---|---|
| Connexion | blocage après 5 échecs par compte / 25 par adresse IP, 15 minutes |
| Inscription, mot de passe oublié, contact, infolettre | 5 à 10 par heure et par adresse IP |
| Demandes de devis | 5 par heure et par IP (`QUOTE_LIMIT_PER_HOUR`) |
| Tickets de support | 10 par heure et par compte (`TICKET_LIMIT_PER_HOUR`) |
| Messages aux agents IA | 6 par minute et par compte, + quota quotidien ou mensuel |
| Webhooks entrants des workflows | 60 par minute et par workflow |
| API v1 | 120/min (anonyme), 600/min (connecté), 20/min (connexion et inscription) |

## Fichiers téléversés

`core/validators.py` : extension autorisée, **vrai contenu vérifié** (Pillow pour les images, signature `%PDF-` pour les PDF),
taille maximale. Noms de fichiers aléatoires pour les photos de profil. Permissions des fichiers `0640`.

## Comptes et administration

- Rôles et permissions : `accounts/roles.py` ; chaque rôle a un groupe de permissions Django (droits minimaux pour l'équipe).
- Seul un superutilisateur peut nommer un membre de l'équipe ou donner les droits d'administration (`accounts/admin.py`).
- **Double authentification obligatoire** pour ouvrir `/admin/` (`REQUIRE_STAFF_2FA`, activé par défaut en production).
- La connexion à l'administration passe par la connexion du site (limitation des essais, 2FA).
- Cookies : `HttpOnly`, `SameSite=Lax`, `Secure` en production ; HTTPS forcé et HSTS en production.

## Journaux et audit

- Journal d'audit (`core.AuditLog`) : paiements, abonnements, remboursements, rôles, workflows, devis, tickets, certificats,
  et **chaque action faite dans l'administration** (copie automatique). Lecture seule, même pour les administrateurs.
  Les champs sensibles (mot de passe, jeton, secret, carte) sont masqués automatiquement.
- Chaque requête a un identifiant (`X-Request-ID`) repris dans toutes les lignes de journal.

## Webhooks

- Stripe : signature vérifiée (`STRIPE_WEBHOOK_SECRET`), traitement idempotent (voir `docs/payments.md`).
- Workflows : jeton aléatoire de 43 caractères dans l'adresse + signature HMAC-SHA256 (obligatoire si cochée), corps limité à 64 Ko.

## À faire avant la mise en production

1. `DJANGO_ENV=production`, une vraie `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` et `SITE_URL` en `https://`.
2. `python manage.py check --deploy` sans avertissement.
3. Activer la 2FA sur tous les comptes de l'équipe.
4. Relire les pages légales avec un juriste (`LEGAL_REVIEWED=1` ensuite).
