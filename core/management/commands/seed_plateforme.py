"""Contenu de départ de la plateforme BATCH CODE IA (sans danger si relancée : rien n'est dupliqué ni écrasé).

    python manage.py seed_plateforme            # agents sur Claude (ANTHROPIC_API_KEY nécessaire pour discuter)
    python manage.py seed_plateforme --demo     # agents sur le fournisseur factice (aucune clé, réponses de démonstration)

Les PRIX des forfaits et des plans sont des PROPOSITIONS : à valider par le propriétaire, puis à modifier dans
l'administration (Solutions → Forfaits ; Commerce → Plans d'abonnement). Aucun chiffre, avis ou client n'est inventé.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

PACKAGES = [
    # (division, nom, résumé, prix, acompte %, délai, mis en avant, livrables)
    ("software", "Site vitrine professionnel", "Un site rapide, bien référencé et facile à mettre à jour.", 1500, 30, 10, False,
     ["Jusqu'à 6 pages", "Design responsive (téléphone, tablette, ordinateur)", "Référencement de base (SEO)", "Formulaire de contact",
      "Mise en ligne et nom de domaine"]),
    ("software", "Application web sur mesure (MVP)", "La première version de votre logiciel, prête pour vos utilisateurs.", 6000, 30, 30, True,
     ["Analyse du besoin et maquettes", "Comptes utilisateurs et rôles", "Base de données et administration", "Paiement en ligne si besoin",
      "Mise en production et 30 jours de support"]),
    ("software", "API et intégration", "Connectez vos outils entre eux avec une API fiable et documentée.", 2500, 30, 15, False,
     ["API REST documentée", "Authentification par jeton", "Connexion à vos services existants", "Tests automatiques"]),
    ("ai", "Audit IA de votre entreprise", "Où l'IA peut vous faire gagner du temps, chiffré et priorisé.", 750, 100, 5, False,
     ["Entretien avec vos équipes", "Cartographie des tâches automatisables", "Plan d'action priorisé", "Estimation des coûts"]),
    ("ai", "Assistant IA pour votre site", "Un assistant qui répond à vos clients 24 h sur 24 avec vos informations.", 2000, 30, 10, True,
     ["Assistant entraîné sur vos contenus", "Intégration à votre site", "Limites et coûts maîtrisés", "Tableau de suivi des conversations"]),
    ("ai", "Agent IA métier sur mesure", "Un agent qui exécute une tâche complète de votre métier, avec vos outils.", 4500, 30, 25, False,
     ["Conception de l'agent et de ses outils", "Connexion à vos données", "Garde-fous et validation humaine", "Formation de votre équipe"]),
    ("automation", "Automatisation d'un processus", "Un processus répétitif automatisé de bout en bout.", 1200, 30, 7, False,
     ["Analyse du processus", "Workflow avec conditions et nouvelles tentatives", "Connexion à 2 outils", "Journal et alertes en cas d'erreur"]),
    ("automation", "Pack 5 automatisations", "Cinq processus automatisés, avec un tableau de suivi.", 4500, 30, 20, True,
     ["5 workflows", "Intégrations (courriel, Slack, CRM, API…)", "Automatisation avec IA si utile", "Suivi pendant 30 jours"]),
    ("academy", "Formation d'équipe (1 journée)", "Python, Django, IA ou automatisation, pour votre équipe, en direct.", 2500, 30, 15, False,
     ["Programme adapté à votre équipe", "Exercices sur vos cas réels", "Accès à Batch Academy pendant 3 mois", "Certificats de suivi"]),
    ("academy", "Coaching individuel (5 heures)", "Un formateur pour avancer sur votre projet, à votre rythme.", 600, 100, 30, False,
     ["5 séances d'une heure en visio", "Revue de code", "Plan de progression"]),
]

YOUTUBE_SLOGAN = ("Demandez une vidéo à votre assistant IA, même depuis votre téléphone : elle est fabriquée avec votre "
                  "voix sur nos serveurs et publiée sur votre chaîne YouTube. Rien à installer.")
YOUTUBE_DESCRIPTION = (
    "Vous demandez une vidéo à votre assistant IA (Claude, ChatGPT…), sur ordinateur ou sur téléphone. Le script, "
    "la voix et la vidéo sont fabriqués sur nos serveurs, puis la vidéo arrive sur votre chaîne YouTube en quelques "
    "minutes. Vous n'installez rien et votre ordinateur ne calcule rien.\n\n"
    "Bêta : les places sont limitées pendant la vérification de l'application par Google. Commencez gratuitement, "
    "puis passez au plan Créateur quand vous publiez souvent.")

PLANS = [
    # (division, nom, prix, période, produit (slug) ou None, avantages, Academy, messages IA, exécutions, mis en avant)
    ("academy", "Academy tout inclus", 29, "month", None, ["Toutes les formations publiées", "Certificats", "Nouveaux cours inclus"], True, None, None, True),
    ("academy", "Academy tout inclus (annuel)", 290, "year", None, ["Toutes les formations publiées", "2 mois offerts"], True, None, None, False),
    ("ai", "Batch AI Pro", 39, "month", None, ["Tous les agents réservés aux abonnés", "1 000 messages par mois", "Historique des conversations"], False, 1000, None, True),
    ("automation", "Automation Pro", 29, "month", None, ["2 000 exécutions par mois", "Toutes les intégrations", "Webhooks signés"], False, None, 2000, True),
    ("software", "Créateur", 19, "month", "youtube-uploader", ["Offre Pro de YouTube Uploader, activée en quelques secondes", "Vidéos fabriquées sur nos serveurs, sans rien installer", "Votre voix, plus de minutes chaque mois"], False, None, None, True),
]

MODELS = [  # (identifiant, nom, $ entrée / M tokens, $ sortie / M tokens) — tarifs Anthropic publiés (novembre 2026)
    ("claude-opus-5-5", "Claude Opus 5.5", "4.00", "20.00"),
    ("claude-sonnet-5-5", "Claude Sonnet 5.5", "2.00", "10.00"),
    ("claude-haiku-5-5", "Claude Haiku 5.5", "0.10", "0.50"),
]

TOOLS = [
    ("Date et heure", "current_datetime", "Donne la date et l'heure actuelles."),
    ("Recherche de formations", "search_courses", "Cherche des formations publiées de Batch Academy par mot-clé."),
    ("Recherche de logiciels", "search_products", "Cherche des logiciels du catalogue Batch Software par mot-clé."),
    ("Forfaits de services", "list_service_packages", "Liste les forfaits de services (prix, délai) d'une division."),
    ("Ma progression", "my_learning_progress", "Donne la progression de l'utilisateur connecté dans ses formations."),
]

AGENTS = [
    {"name": "Conseiller Batch Code IA", "category": "assistants", "status": "live", "access": "public", "icon": "◆",
     "tagline": "Trouvez la bonne solution : formation, logiciel, agent IA ou automatisation.",
     "tools": ["current_datetime", "search_courses", "search_products", "list_service_packages"],
     "prompt": "Tu es le conseiller de BATCH CODE IA. Tu aides chaque visiteur à trouver la solution adaptée : une formation "
               "(Batch Academy), un logiciel (Batch Software), un agent IA (Batch AI) ou une automatisation (Batch Automation). "
               "Pose une ou deux questions sur son besoin, puis propose une à trois options concrètes avec leur lien. Utilise les "
               "outils pour donner les vrais prix et les vraies formations ; n'invente jamais un prix. Pour un projet sur mesure, "
               "propose la demande de devis : /solutions/devis/.",
     "starters": ["Je veux automatiser mes factures", "Quelle formation pour débuter en Python ?", "Combien coûte un site vitrine ?"]},
    {"name": "Copilote Python", "category": "copilots", "status": "live", "access": "public", "icon": "⌘",
     "tagline": "Un copilote qui explique, corrige et améliore votre code Python et Django.",
     "tools": ["search_courses", "my_learning_progress"],
     "prompt": "Tu es un copilote de programmation Python et Django, pédagogue et précis. Explique simplement, montre du code "
               "court et correct, et signale les erreurs de sécurité. Si l'utilisateur débute, recommande une formation adaptée "
               "avec l'outil de recherche de formations.",
     "starters": ["Explique-moi les décorateurs", "Pourquoi mon formulaire Django ne s'enregistre pas ?"]},
    {"name": "Rédacteur LinkedIn", "category": "agents", "status": "beta", "access": "subscribers", "icon": "✎",
     "tagline": "Des publications LinkedIn claires et professionnelles à partir de vos idées.",
     "tools": [],
     "prompt": "Tu rédiges des publications LinkedIn pour des entrepreneurs et des équipes. Demande le sujet, le public et le ton si "
               "ce n'est pas précisé. Propose deux versions courtes (moins de 1 300 caractères), sans emojis excessifs, avec une "
               "accroche et un appel à l'action. N'invente aucun chiffre ni témoignage.",
     "starters": ["Annonce le lancement de notre nouveau service", "Partage une leçon apprise cette semaine"]},
]

BLOG = [
    ("automation", "Qu'est-ce qu'un workflow d'automatisation ?", "Déclencheur, conditions, actions : les trois briques d'une automatisation qui marche.",
     "## Trois briques\n\nUn workflow commence par un **déclencheur** : un paiement reçu, un formulaire envoyé, une heure précise.\n\n"
     "Viennent ensuite des **conditions** : continuer seulement si le montant dépasse un seuil, si le client est nouveau…\n\n"
     "Enfin, des **actions** : envoyer un courriel, publier un message Slack, créer une fiche dans le CRM, demander un résumé à un agent IA.\n\n"
     "## Pourquoi c'est rentable\n\nUne tâche de dix minutes répétée vingt fois par semaine, c'est plus de trois heures récupérées chaque semaine.\n\n"
     "## Par où commencer\n\n- Listez les tâches que vous faites toujours de la même façon\n- Choisissez la plus fréquente\n"
     "- Décrivez-la étape par étape\n\nVous pouvez créer vos workflows dans [Batch Automation](/automation/) ou nous demander de le faire pour vous."),
    ("ai", "Agent IA, copilote, assistant : quelle différence ?", "Trois façons d'utiliser l'IA dans une entreprise, et comment choisir.",
     "## L'assistant\n\nIl **répond** à des questions avec vos informations : service client, questions internes.\n\n"
     "## Le copilote\n\nIl **aide** une personne pendant son travail : rédiger, coder, analyser. La personne garde la main.\n\n"
     "## L'agent\n\nIl **exécute** une tâche complète en utilisant des outils : chercher une information, remplir un document, "
     "envoyer un message. Il faut des garde-fous et, souvent, une validation humaine.\n\n"
     "## Comment choisir\n\nCommencez par l'assistant ou le copilote : ils apportent de la valeur vite et sans risque. "
     "Passez à l'agent quand la tâche est bien définie. Découvrez nos agents sur [Batch AI](/ai/)."),
    ("academy", "Apprendre Python en partant de zéro : le bon ordre", "Les étapes pour passer des bases à votre première application web.",
     "## 1. Les bases\n\nVariables, conditions, boucles, fonctions. Pratiquez chaque jour, même vingt minutes.\n\n"
     "## 2. Les objets\n\nClasses et objets : indispensables pour comprendre Django.\n\n"
     "## 3. Le web avec Django\n\nModèles, vues, gabarits, formulaires, puis la mise en ligne.\n\n"
     "## 4. Un vrai projet\n\nRien ne remplace un projet personnel terminé et en ligne.\n\n"
     "Toutes ces étapes sont dans [Batch Academy](/academy/)."),
]

DOCS = [
    ("guide", "Bien démarrer", "Les quatre divisions et votre espace client.",
     "## Les quatre divisions\n\n- **Batch AI** : agents, copilotes et assistants IA ([/ai/](/ai/))\n- **Batch Software** : logiciels et API "
     "([/software/](/software/))\n- **Batch Automation** : workflows et intégrations ([/automation/](/automation/))\n- **Batch Academy** : "
     "formations ([/academy/](/academy/))\n\n## Votre espace\n\nTout se retrouve dans [votre tableau de bord](/dashboard/) : commandes, "
     "abonnements, factures, agents, automatisations et support."),
    ("api", "API v1 : authentification", "Obtenir un jeton et appeler l'API.",
     "## Obtenir un jeton\n\n```bash\ncurl -X POST https://batchcodeia.com/api/v1/auth/login/ -H \"Content-Type: application/json\" "
     "-d '{\"username\": \"vous\", \"password\": \"…\"}'\n```\n\n## L'utiliser\n\nAjoutez l'en-tête `Authorization: Bearer <jeton>` "
     "à chaque requête. La liste des adresses est sur `/api/v1/`.\n\n## Erreurs\n\nToutes les erreurs ont la forme "
     "`{\"error\": {\"code\", \"message\", \"details\"}}`."),
    ("automation", "Webhooks des workflows", "Déclencher un workflow depuis un autre service.",
     "## L'adresse\n\nChaque workflow « Webhook entrant » a une adresse secrète, affichée sur sa page.\n\n## La signature\n\n"
     "Envoyez l'en-tête `X-Batch-Signature: sha256=<hmac>`, où le HMAC-SHA256 est calculé sur le corps de la requête avec le secret "
     "du workflow. Cochez « Signature HMAC obligatoire » pour refuser toute requête non signée."),
    ("ai", "Agents IA : limites et abonnements", "Messages gratuits, quotas et confidentialité.",
     "## Messages gratuits\n\nChaque agent public offre quelques messages gratuits par jour.\n\n## Abonnement\n\n"
     "Batch AI Pro donne accès aux agents réservés aux abonnés et à un quota mensuel de messages.\n\n## Confidentialité\n\n"
     "Vos conversations ne sont visibles que par vous. Les outils des agents s'exécutent sur nos serveurs, en lecture seule."),
]


class Command(BaseCommand):
    help = "Crée le contenu de départ de la plateforme (forfaits, plans, produit, agents IA, articles, documentation)."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true", help="Agents sur le fournisseur factice (sans clé d'API).")

    @transaction.atomic
    def handle(self, *args, **options):
        from accounts.roles import sync_system_roles

        sync_system_roles()
        product = self._catalog()
        self._packages()
        self._plans(product)
        self._agents(product, options["demo"])
        self._content()
        self.stdout.write(self.style.SUCCESS(
            "Contenu de départ prêt. Les prix sont des propositions : validez-les dans l'administration avant la mise en ligne."))

    def _catalog(self):
        from catalog.models import Product, ProductCategory, ProductFeature

        category, _ = ProductCategory.objects.get_or_create(slug="outils-video-ia", defaults={"name": "Outils vidéo et IA"})
        product, created = Product.objects.get_or_create(slug="youtube-uploader", defaults={
            # Bêta jusqu'à la vérification de l'application par Google (décision D11) ; texte du nouveau parcours (lot 4)
            "name": "YouTube Uploader", "product_type": Product.Type.API, "category": category, "status": Product.Status.BETA,
            "tagline": YOUTUBE_SLOGAN, "description": YOUTUBE_DESCRIPTION,
            "website_url": "https://api.batchcodeia.com", "pricing_note": "par mois", "is_featured": True,
        })
        if created:
            for i, (title, desc) in enumerate([
                ("Connecteur MCP", "Utilisable depuis un assistant IA compatible MCP, avec connexion sécurisée OAuth 2.1."),
                ("Votre voix", "Narration générée avec la voix de l'utilisateur."),
                ("Publication YouTube", "Envoi sur la chaîne de l'utilisateur, avec suivi de l'état de la vidéo."),
            ]):
                ProductFeature.objects.create(product=product, title=title, description=desc, position=i)
            self.stdout.write("  produit : YouTube Uploader")
        return product

    def _packages(self):
        from solutions.models import ServicePackage

        for i, (division, name, summary, price, deposit, days, featured, deliverables) in enumerate(PACKAGES):
            _, created = ServicePackage.objects.get_or_create(name=name, defaults={
                "division": division, "summary": summary, "price": Decimal(price), "deposit_percent": deposit,
                "delivery_days": days, "is_featured": featured, "deliverables": deliverables, "position": i})
            if created:
                self.stdout.write(f"  forfait : {name} ({price} $)")

    def _plans(self, product):
        from billing.models import SubscriptionPlan

        for i, (division, name, price, interval, product_slug, features, academy, ai, runs, featured) in enumerate(PLANS):
            _, created = SubscriptionPlan.objects.get_or_create(name=name, division=division, defaults={
                "price": Decimal(price), "interval": interval, "product": product if product_slug == product.slug else None,
                "features": features, "grants_academy": academy, "ai_messages_per_month": ai, "automation_runs_per_month": runs,
                "is_featured": featured, "position": i})
            if created:
                self.stdout.write(f"  plan : {name} ({price} $/{interval})")

    def _agents(self, product, demo):
        from agents.models import AgentConfiguration, AgentTool, AIAgent, AIModel, AIProvider
        from agents.tools import REGISTRY

        anthropic, _ = AIProvider.objects.get_or_create(slug="anthropic", defaults={
            "name": "Anthropic (Claude)", "kind": AIProvider.Kind.ANTHROPIC, "api_key_env": "ANTHROPIC_API_KEY"})
        AIProvider.objects.get_or_create(slug="openai", defaults={
            "name": "OpenAI", "kind": AIProvider.Kind.OPENAI, "api_key_env": "OPENAI_API_KEY", "is_active": False})
        fake, _ = AIProvider.objects.get_or_create(slug="demo", defaults={"name": "Démonstration (sans clé)", "kind": AIProvider.Kind.FAKE})
        models = {}
        for model_id, name, cin, cout in MODELS:
            models[model_id], _ = AIModel.objects.get_or_create(provider=anthropic, model_id=model_id, defaults={
                "name": name, "input_cost_per_mtok": Decimal(cin), "output_cost_per_mtok": Decimal(cout),
                "context_window": 1_000_000, "max_output_tokens": 16_000})
        demo_model, _ = AIModel.objects.get_or_create(provider=fake, model_id="demo", defaults={"name": "Démonstration"})
        tools = {}
        for name, handler, desc in TOOLS:
            tools[handler], _ = AgentTool.objects.get_or_create(slug=handler, defaults={
                "name": name, "handler": handler, "description": desc, "input_schema": REGISTRY[handler]["schema"]})
        for i, spec in enumerate(AGENTS):
            agent, created = AIAgent.objects.get_or_create(name=spec["name"], defaults={
                "category": spec["category"], "status": spec["status"], "access": spec["access"], "icon": spec["icon"],
                "tagline": spec["tagline"], "system_prompt": spec["prompt"], "starter_prompts": spec["starters"], "position": i,
                "model": demo_model if demo else models["claude-opus-5-5"]})
            if created:
                agent.tools.set([tools[h] for h in spec["tools"]])
                AgentConfiguration.objects.create(agent=agent, effort="medium" if spec["category"] != "assistants" else "low")
                self.stdout.write(f"  agent : {agent.name}")

    def _content(self):
        from django.contrib.auth import get_user_model

        from content.models import BlogPost, DocumentationPage

        author = get_user_model().objects.filter(is_superuser=True).order_by("pk").first()
        for division, title, excerpt, body in BLOG:
            _, created = BlogPost.objects.get_or_create(title=title, defaults={
                "division": division, "excerpt": excerpt, "body": body, "status": BlogPost.Status.PUBLISHED, "author": author})
            if created:
                self.stdout.write(f"  article : {title}")
        for i, (section, title, summary, body) in enumerate(DOCS):
            _, created = DocumentationPage.objects.get_or_create(section=section, title=title, defaults={
                "summary": summary, "body": body, "position": i})
            if created:
                self.stdout.write(f"  documentation : {section} / {title}")
