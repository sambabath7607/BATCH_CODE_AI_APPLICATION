"""
Configuration Django de Batch Code IA (marketplace de formations + LMS).

Les secrets et clés d'API se lisent dans les variables d'environnement
(voir .env.example). Rien de sensible n'est écrit en dur ici.
"""
from decimal import Decimal
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Le fichier .env est lu au démarrage, mais pas pendant les tests (DJANGO_TESTING=1) :
# les tests n'utilisent ainsi jamais les vraies clés (Stripe, Claude…).
if not os.environ.get("DJANGO_TESTING"):
    load_dotenv(BASE_DIR / ".env")


def env(name, default=""):
    return os.environ.get(name, default)


def env_int(name, default):
    """Nombre entier positif lu dans .env ; une valeur absente, mal tapée ou inférieure à 1 donne la valeur par défaut."""
    try:
        value = int(env(name, "").strip())
    except ValueError:
        return default
    return value if value >= 1 else default


# Environnement : development (défaut), staging ou production. Les différences viennent des variables ci-dessous.
DJANGO_ENV = env("DJANGO_ENV", "development").strip().lower()
if DJANGO_ENV not in ("development", "staging", "production"):
    DJANGO_ENV = "development"
IS_PRODUCTION_LIKE = DJANGO_ENV in ("staging", "production")

# Noms courts acceptés aussi (SECRET_KEY, DEBUG, ALLOWED_HOSTS), comme dans le cahier des charges.
SECRET_KEY = env("DJANGO_SECRET_KEY") or env("SECRET_KEY") or "dev-only-change-me"
DEBUG = (env("DJANGO_DEBUG") or env("DEBUG") or ("0" if IS_PRODUCTION_LIKE else "1")) in ("1", "true", "True")
ALLOWED_HOSTS = [h for h in (env("DJANGO_ALLOWED_HOSTS") or env("ALLOWED_HOSTS") or "localhost,127.0.0.1,testserver").split(",") if h]
if IS_PRODUCTION_LIKE and SECRET_KEY == "dev-only-change-me" and env("DJANGO_TESTING") != "1":
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("DJANGO_SECRET_KEY doit être définie en staging et en production.")
CSRF_TRUSTED_ORIGINS = [o for o in env("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "accounts",
    "courses",
    "marketplace",
    "learning",
    "ai_engine",
    "analytics",
    "notifications",
    "chat",
    "live",
    "cohortes",  # sessions de formation à places limitées
    "api",
    "pages",
    # Plateforme BATCH CODE IA (voir docs/architecture.md)
    "core",
    "catalog",
    "agents",
    "automation",
    "billing",
    "solutions",
    "support",
    "content",
    "dashboard",
    "academy",
    "django.contrib.sitemaps",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # sert les fichiers statiques en production
    "django.middleware.gzip.GZipMiddleware",  # compression des pages (performance)
    "core.middleware.RequestIdMiddleware",  # identifiant de requête dans les journaux + en-têtes de sécurité
    "core.metrics.MetricsMiddleware",  # compteurs de requêtes et d'erreurs (/metrics/)
    "django.contrib.sessions.middleware.SessionMiddleware",
    "config.middleware.SiteLocaleMiddleware",  # langue : témoin, sinon préférence du navigateur, sinon français
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "config.middleware.LastSeenMiddleware",  # « en ligne » sur la page administrateur
    "django.contrib.messages.middleware.MessageMiddleware",
    "core.middleware.StaffTwoFactorMiddleware",  # 2FA obligatoire pour l'administration (REQUIRE_STAFF_2FA)
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "notifications.context_processors.unread",
                "pages.context_processors.site",
                "core.context_processors.platform",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

def database_from_url(url):
    """postgres://utilisateur:motdepasse@hote:5432/nom_base → réglage Django (PostgreSQL)."""
    from urllib.parse import unquote, urlparse

    parts = urlparse(url)
    if parts.scheme not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL doit commencer par postgres:// ou postgresql://")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parts.path.lstrip("/")),
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": parts.hostname or "",
        "PORT": str(parts.port or ""),
        "CONN_MAX_AGE": 60,
    }


# SQLite en développement ; en production, DATABASE_URL pointe vers PostgreSQL.
DATABASES = {
    "default": database_from_url(env("DATABASE_URL")) if env("DATABASE_URL") else {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "accounts:dashboard"
LOGOUT_REDIRECT_URL = "pages:home"

LANGUAGE_CODE = "fr"
LANGUAGES = [("fr", "Français"), ("en", "English")]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "America/Toronto"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = Path(env("DJANGO_MEDIA_ROOT")) if env("DJANGO_MEDIA_ROOT") else BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Les courriels s'affichent dans la console tant qu'aucun SMTP n'est configuré.
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Batch Code IA <no-reply@batchcodeia.local>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL
# Serveur SMTP (utilisé quand EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend)
EMAIL_HOST = env("EMAIL_HOST", "localhost")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = env("EMAIL_USE_TLS", "1") == "1"

# --- Limites contre les abus (réglables dans .env, puis redémarrer le site) ---
# Connexion : blocage après N mauvais mots de passe sur un compte ou depuis une adresse IP, pendant N minutes.
LOGIN_MAX_USER_FAILURES = env_int("LOGIN_MAX_USER_FAILURES", 5)
LOGIN_MAX_IP_FAILURES = env_int("LOGIN_MAX_IP_FAILURES", 25)
LOGIN_LOCK_MINUTES = env_int("LOGIN_LOCK_MINUTES", 15)
# Nombre maximum de demandes par heure.
SIGNUP_LIMIT_PER_HOUR = env_int("SIGNUP_LIMIT_PER_HOUR", 5)                    # inscriptions par adresse IP
PASSWORD_RESET_LIMIT_PER_HOUR = env_int("PASSWORD_RESET_LIMIT_PER_HOUR", 5)    # « mot de passe oublié » par adresse IP
PASSWORD_RESET_LIMIT_PER_EMAIL = env_int("PASSWORD_RESET_LIMIT_PER_EMAIL", 3)  # « mot de passe oublié » par courriel
CONTACT_LIMIT_PER_HOUR = env_int("CONTACT_LIMIT_PER_HOUR", 5)                  # messages de contact par adresse IP
NEWSLETTER_LIMIT_PER_HOUR = env_int("NEWSLETTER_LIMIT_PER_HOUR", 10)           # inscriptions à l'infolettre par adresse IP
VERIFY_EMAIL_LIMIT_PER_HOUR = env_int("VERIFY_EMAIL_LIMIT_PER_HOUR", 3)        # renvois du courriel de confirmation par compte
QUOTE_LIMIT_PER_HOUR = env_int("QUOTE_LIMIT_PER_HOUR", 5)                      # demandes de devis par adresse IP
TICKET_LIMIT_PER_HOUR = env_int("TICKET_LIMIT_PER_HOUR", 10)                   # tickets de support par compte
AI_MESSAGES_PER_MINUTE = env_int("AI_MESSAGES_PER_MINUTE", 6)                  # messages à un agent IA par compte
WORKFLOW_HOOK_LIMIT_PER_MINUTE = env_int("WORKFLOW_HOOK_LIMIT_PER_MINUTE", 60)  # déclenchements webhook par workflow
# Infolettres : courriels envoyés aux abonnés par 24 heures (l'offre gratuite de Brevo en permet 300, tout compris).
NEWSLETTER_DAILY_LIMIT = env_int("NEWSLETTER_DAILY_LIMIT", 250)

# --- Paiement (Stripe, mode test) ---
SITE_URL = env("SITE_URL", "http://localhost:8000")
STRIPE_SECRET_KEY = env("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = env("STRIPE_PUBLISHABLE_KEY")
STRIPE_WEBHOOK_SECRET = env("STRIPE_WEBHOOK_SECRET")
PLATFORM_COMMISSION_PERCENT = int(env("PLATFORM_COMMISSION_PERCENT", "20"))
CURRENCY = env("CURRENCY", "cad")
# Courriel vérifié exigé pour acheter et publier. Activé par défaut en production.
REQUIRE_VERIFIED_EMAIL = env("REQUIRE_VERIFIED_EMAIL", "0" if DEBUG else "1") == "1"

# --- Offres et pont (YouTube Uploader : un abonnement payé ici donne l'offre Pro sur api.batchcodeia.com) ---
# Secret partagé avec le service (même valeur dans les deux .env) ; vide = aucun appel n'est envoyé.
PONT_SECRET = "" if env("DJANGO_TESTING") == "1" else env("PONT_SECRET")   # tests : jamais d'appel réel
# Adresse du point d'entrée du service qui reçoit l'état des abonnements
PONT_URL = env("PONT_URL") or "https://api.batchcodeia.com/youtube/api/v1/interne/abonnements/"
PONT_TIMEOUT = 5                       # secondes : le client attend au plus 5 s, sinon nouvel essai en tâche de fond
YOUTUBE_UPLOADER_SLUG = "youtube-uploader"  # produit du catalogue relié au service
YOUTUBE_UPLOADER_URL = env("YOUTUBE_UPLOADER_URL") or "https://api.batchcodeia.com"
# --- fin du bloc « Offres et pont » ---
# 1 = un professeur ne publie un nouveau cours qu'après validation par un administrateur.
COURSE_REVIEW_REQUIRED = env("COURSE_REVIEW_REQUIRED", "0") == "1"
# 1 = les visiteurs peuvent s'inscrire comme professeur. 0 (défaut) = inscription étudiant seulement.
TEACHER_SIGNUP_ENABLED = env("TEACHER_SIGNUP_ENABLED", "0") == "1"
# Note minimale (sur 100) pour réussir un devoir. Le certificat exige que tous les devoirs soient corrigés et réussis.
ASSIGNMENT_PASS_MARK = int(env("ASSIGNMENT_PASS_MARK", "50"))
# Taxes : "TPS:5,TVQ:9.975". Vide = aucune taxe. Les numéros d'inscription s'affichent sur la facture.
TAX_RATES = [
    (name.strip(), Decimal(rate))
    for name, rate in (part.split(":") for part in env("TAX_RATES", "").split(",") if ":" in part)
]
TAX_NUMBERS = env("TAX_NUMBERS", "")  # ex. "TPS 123456789 RT0001 · TVQ 1234567890 TQ0001"
YOUTUBE_URL = env("YOUTUBE_URL", "https://www.youtube.com/@batchcodeia")
LINKEDIN_URL = env("LINKEDIN_URL")  # pages sociales du pied de page (vide = lien masqué)
GITHUB_URL = env("GITHUB_URL")

# --- Entreprise (pages légales, factures, contact) ---
COMPANY_NAME = env("COMPANY_NAME", "Batch Code IA")
COMPANY_LEGAL_NAME = env("COMPANY_LEGAL_NAME", "[Nom légal de l'entreprise]")
COMPANY_ADDRESS = env("COMPANY_ADDRESS", "[Adresse de l'entreprise, Québec, Canada]")
CONTACT_EMAIL = env("CONTACT_EMAIL", "contact@batchcodeia.local")
PRIVACY_OFFICER_NAME = env("PRIVACY_OFFICER_NAME", "[Nom de la personne responsable de la protection des renseignements personnels]")
# Mettre à 1 une fois les pages légales relues et adaptées par un juriste : le bandeau d'avertissement disparaît.
LEGAL_REVIEWED = env("LEGAL_REVIEWED", "0") == "1"
# Remboursement : délai (jours) et progression maximale (%) pour qu'une demande soit acceptée automatiquement.
REFUND_WINDOW_DAYS = int(env("REFUND_WINDOW_DAYS", "30"))
# Stripe Connect : les professeurs sont payés par virement Stripe après ce délai (à défaut : le délai de remboursement).
PAYOUT_HOLD_DAYS = int(env("PAYOUT_HOLD_DAYS", env("REFUND_WINDOW_DAYS", "30")))
# Paiement en mensualités : nombres de versements proposés (vide = désactivé) et total minimum.
# Abonnement « Notions de base » : prix mensuel avant taxes.
SUBSCRIPTION_PRICE = Decimal(env("SUBSCRIPTION_PRICE", "9.99"))
INSTALLMENT_OPTIONS = [int(n) for n in env("INSTALLMENT_OPTIONS", "3,6").split(",") if n.strip().isdigit()]
INSTALLMENT_MIN_TOTAL = Decimal(env("INSTALLMENT_MIN_TOTAL", "60"))
# Licences d'équipe : rabais de volume « places:pourcentage » et nombre maximal de places par commande.
LICENSE_DISCOUNTS = sorted(
    (int(a), int(b)) for a, b in (x.split(":") for x in env("LICENSE_DISCOUNTS", "5:10,10:15,25:20").split(",") if ":" in x)
)
LICENSE_MAX_SEATS = int(env("LICENSE_MAX_SEATS", "200"))
# Séances en direct : serveur Jitsi Meet. meet.jit.si convient pour essayer ; en production, installez votre
# propre Jitsi ou utilisez un abonnement (JaaS) et mettez son domaine ici.
JITSI_DOMAIN = env("JITSI_DOMAIN", "meet.jit.si")
# Connexion avec Google / GitHub (facultatif ; le bouton apparaît quand les deux valeurs sont renseignées).
GOOGLE_CLIENT_ID = env("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = env("GOOGLE_CLIENT_SECRET", "")
GITHUB_CLIENT_ID = env("GITHUB_CLIENT_ID", "")
GITHUB_CLIENT_SECRET = env("GITHUB_CLIENT_SECRET", "")
# Vidéo hébergée : taille maximale d'un fichier téléversé sur le serveur (Mo).
VIDEO_MAX_MB = int(env("VIDEO_MAX_MB", "500"))
# Mux (facultatif) : vidéo en lecture adaptative avec liens signés. Clés à créer dans le tableau de bord Mux.
MUX_TOKEN_ID = env("MUX_TOKEN_ID", "")
MUX_TOKEN_SECRET = env("MUX_TOKEN_SECRET", "")
MUX_WEBHOOK_SECRET = env("MUX_WEBHOOK_SECRET", "")
MUX_SIGNING_KEY_ID = env("MUX_SIGNING_KEY_ID", "")
MUX_SIGNING_PRIVATE_KEY = env("MUX_SIGNING_PRIVATE_KEY", "")  # clé privée RSA encodée en base64

# Sous-titres automatiques des vidéos téléversées : service de transcription compatible avec l'API OpenAI
# (/audio/transcriptions). Sans clé, le bouton « sous-titres automatiques » n'apparaît pas.
TRANSCRIBE_API_URL = env("TRANSCRIBE_API_URL", "https://api.openai.com/v1")
TRANSCRIBE_API_KEY = env("TRANSCRIBE_API_KEY", "")
TRANSCRIBE_MODEL = env("TRANSCRIBE_MODEL", "whisper-1")
TRANSCRIBE_SYNC = False  # vrai dans les tests : pas de fil d'exécution en arrière-plan
# Notifications push de l'application mobile (service Expo). Mettre 0 pour désactiver.
PUSH_ENABLED = env("PUSH_ENABLED", "1") == "1"
CONNECT_COUNTRIES = [c.strip().upper() for c in env("CONNECT_COUNTRIES", "CA").split(",") if c.strip()]
REFUND_MAX_PROGRESS = int(env("REFUND_MAX_PROGRESS", "30"))
# Python s'exécute dans le navigateur de l'étudiant (Pyodide). Adresse du dossier contenant pyodide.js :
PYODIDE_BASE_URL = env("PYODIDE_BASE_URL", "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/")

# --- IA (API Claude) ---
ANTHROPIC_API_KEY = env("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = env("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# --- Batch AI : fournisseurs de modèles (agents/providers). Les clés restent dans l'environnement ;
# la base ne garde que le NOM de la variable (ex. ANTHROPIC_API_KEY, OPENAI_API_KEY, AI_PROVIDER_API_KEY).
AI_DEFAULT_PROVIDER = env("AI_DEFAULT_PROVIDER", "anthropic")
AI_PROVIDER_API_KEY = env("AI_PROVIDER_API_KEY")  # clé d'un fournisseur « compatible OpenAI » au choix
OPENAI_API_KEY = env("OPENAI_API_KEY")
AI_REQUEST_TIMEOUT = env_int("AI_REQUEST_TIMEOUT", 60)
AI_FREE_MESSAGES_PER_DAY = env_int("AI_FREE_MESSAGES_PER_DAY", 10)  # sans abonnement, par agent et par utilisateur

# --- Batch Automation ---
AUTOMATION_HTTP_TIMEOUT = env_int("AUTOMATION_HTTP_TIMEOUT", 15)
AUTOMATION_FREE_RUNS_PER_MONTH = env_int("AUTOMATION_FREE_RUNS_PER_MONTH", 100)
# 1 = autorise les appels vers des adresses locales (uniquement pour le développement).
AUTOMATION_ALLOW_PRIVATE_HOSTS = env("AUTOMATION_ALLOW_PRIVATE_HOSTS", "0") == "1"

# --- Objectif d'affaires : revenus mensuels visés (tableau des revenus de l'administration) ---
REVENUE_MONTHLY_TARGET = Decimal(env("REVENUE_MONTHLY_TARGET", "10000"))
# Courriel qui reçoit les demandes de devis et les nouveaux tickets de support.
SALES_EMAIL = env("SALES_EMAIL", env("CONTACT_EMAIL", "contact@batchcodeia.local"))

# --- Redis, cache et tâches de fond (Celery) ---
# Sans REDIS_URL : cache en mémoire et tâches exécutées immédiatement (aucun service à installer en local).
REDIS_URL = env("REDIS_URL")
if REDIS_URL:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": REDIS_URL,
                          "TIMEOUT": 300, "KEY_PREFIX": "bci"}}
else:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "bci"}}
CELERY_BROKER_URL = REDIS_URL or "memory://"
CELERY_RESULT_BACKEND = None
CELERY_TASK_ALWAYS_EAGER = not REDIS_URL or env("DJANGO_TESTING") == "1"
CELERY_TASK_EAGER_PROPAGATES = env("DJANGO_TESTING") == "1"
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_TIME_LIMIT = 600
CELERY_TIMEZONE = "America/Toronto"
CELERY_TASK_DEFAULT_QUEUE = "default"

# --- Observabilité ---
# Suivi des erreurs : chaque erreur 500 est envoyée par courriel à ces adresses. Format : "Nom:courriel,Nom2:courriel2".
ADMINS = [tuple(part.split(":", 1)) for part in env("ADMINS", "").split(",") if ":" in part]
# Jeton qui donne accès à /metrics/ (outil de surveillance). Vide : réservé aux comptes de l'équipe connectés.
METRICS_TOKEN = env("METRICS_TOKEN")

# --- Journalisation : console (lue par systemd/journalctl ou Docker), niveau réglable ---
LOG_LEVEL = env("LOG_LEVEL", "INFO")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"request_id": {"()": "core.middleware.RequestIdFilter"}},
    "formatters": {"standard": {"format": "%(asctime)s %(levelname)s [%(name)s] [%(request_id)s] %(message)s"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "standard", "filters": ["request_id"]},
        "mail_admins": {"class": "django.utils.log.AdminEmailHandler", "level": "ERROR", "include_html": False},
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        # Erreurs 500 : journal + courriel aux administrateurs (ADMINS), sans données sensibles de la requête.
        "django.request": {"handlers": ["console", "mail_admins"], "level": "WARNING", "propagate": False},
        "audit": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

if env("DJANGO_TESTING") == "1":
    # hachage rapide et dossier de fichiers temporaire : uniquement pour la suite de tests
    import tempfile

    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    MEDIA_ROOT = tempfile.mkdtemp(prefix="batchcodeia-tests-")
    PUSH_SYNC = True
    TRANSCRIBE_SYNC = True

# --- Sécurité des comptes d'administration et des cookies ---
# 1 = un membre de l'équipe doit avoir activé la double authentification pour ouvrir /admin/ (défaut : activé hors DEBUG).
REQUIRE_STAFF_2FA = env("REQUIRE_STAFF_2FA", "0" if DEBUG else "1") == "1"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
DATA_UPLOAD_MAX_MEMORY_SIZE = env_int("DATA_UPLOAD_MAX_MB", 10) * 1024 * 1024
FILE_UPLOAD_PERMISSIONS = 0o640

# --- Production (DJANGO_DEBUG=0) : HTTPS, cookies sécurisés, en-têtes de sécurité ---
if not DEBUG:
    SECURE_SSL_REDIRECT = env("DJANGO_SSL_REDIRECT", "1") == "1"
    if env("DJANGO_BEHIND_PROXY", "1") == "1":
        # le serveur est derrière un proxy HTTPS (Nginx, plateforme d'hébergement…)
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(env("DJANGO_HSTS_SECONDS", "3600"))  # augmentez (ex. 31536000) une fois le HTTPS validé
    # Sous-domaines et liste de préchargement des navigateurs : décision du propriétaire (tous les sous-domaines,
    # dont api.batchcodeia.com, doivent être en HTTPS). Désactivé par défaut ; avertissements correspondants masqués.
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env("DJANGO_HSTS_SUBDOMAINS", "0") == "1"
    SECURE_HSTS_PRELOAD = env("DJANGO_HSTS_PRELOAD", "0") == "1"
    SILENCED_SYSTEM_CHECKS = [c for c, on in (("security.W005", SECURE_HSTS_INCLUDE_SUBDOMAINS),
                                              ("security.W021", SECURE_HSTS_PRELOAD)) if not on]
    SECURE_CONTENT_TYPE_NOSNIFF = True

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "api.auth.BearerTokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    # Limitation du débit (protection de l'API) : réglable dans .env.
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": env("API_THROTTLE_ANON", "120/min"),
        "user": env("API_THROTTLE_USER", "600/min"),
        "auth": env("API_THROTTLE_AUTH", "20/min"),  # connexion et inscription par l'API
    },
}

if env("DJANGO_TESTING") == "1":
    # Les tests enchaînent des centaines de requêtes : limites très hautes (un test dédié vérifie la limitation).
    REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {"anon": "100000/min", "user": "100000/min", "auth": "100000/min"}
