"""Architecture de marque de BATCH CODE IA : la marque mère et ses quatre divisions (image du cahier des charges).

Source unique utilisée par les modèles (champ « division »), le menu, les pages de division, le SEO et le design system.
Ajouter une sous-division = ajouter une entrée ici ; aucune migration n'est nécessaire.
"""
from dataclasses import dataclass, field

from django.db import models
from django.utils.translation import gettext_lazy as _

BRAND_NAME = "BATCH CODE IA"
BRAND_POSITIONING = "AI • SOFTWARE • AUTOMATION • EDUCATION"


class Division(models.TextChoices):
    AI = "ai", "Batch AI"
    SOFTWARE = "software", "Batch Software"
    AUTOMATION = "automation", "Batch Automation"
    ACADEMY = "academy", "Batch Academy"


@dataclass(frozen=True)
class SubDivision:
    slug: str
    name: str
    description: str


@dataclass(frozen=True)
class MenuItem:
    """Entrée d'un mega-menu : libellé, adresse (nom d'URL + arguments), une ligne d'explication, icône."""
    label: str
    url_name: str
    description: str
    icon: str
    args: tuple = ()


@dataclass(frozen=True)
class DivisionInfo:
    code: str
    name: str
    tagline: str
    description: str
    color: str          # conservé pour compatibilité ; une seule couleur d'accent dans le design system
    icon: str           # nom de l'icône au trait (templates/components/icon.html)
    url_name: str       # page d'accueil de la division
    offers: list = field(default_factory=list)
    subdivisions: list = field(default_factory=list)
    menu: list = field(default_factory=list)  # entrées du mega-menu


DIVISIONS = {
    Division.AI: DivisionInfo(
        code="ai", name="Batch AI", icon="ai", color="ai", url_name="agents:home",
        tagline=_("Agents, copilotes et solutions d'intelligence artificielle"),
        description=_("Des agents IA spécialisés, des copilotes et des assistants intelligents qui travaillent pour votre entreprise."),
        offers=[_("Agents d'intelligence artificielle"), _("Copilotes IA"), _("Assistants intelligents"),
                _("Agents spécialisés pour les entreprises"), _("Solutions IA personnalisées")],
        subdivisions=[
            SubDivision("agents", "AI Agents", _("Des agents autonomes qui exécutent des tâches complètes.")),
            SubDivision("copilots", "AI Copilots", _("Des copilotes qui assistent vos équipes au quotidien.")),
            SubDivision("solutions", "AI Solutions", _("Des solutions IA conçues sur mesure pour votre métier.")),
        ],
        menu=[
            MenuItem(_("Agents"), "agents:list", _("Des agents qui exécutent des tâches complètes."), "agent", ("agents",)),
            MenuItem(_("Copilotes"), "agents:list", _("Une aide au quotidien pour vos équipes."), "copilot", ("copilots",)),
            MenuItem(_("Solutions IA"), "agents:list", _("Des solutions conçues pour votre métier."), "puzzle", ("solutions",)),
            MenuItem(_("Plateforme IA"), "agents:home", _("Modèles, outils, quotas et coûts maîtrisés."), "layers"),
        ],
    ),
    Division.SOFTWARE: DivisionInfo(
        code="software", name="Batch Software", icon="software", color="software", url_name="catalog:home",
        tagline=_("SaaS, applications, outils et API"),
        description=_("Des logiciels prêts à l'emploi et des applications sur mesure pour les entreprises et les développeurs."),
        offers=[_("Applications web"), _("SaaS"), _("Outils pour entreprises"), _("Outils pour développeurs"),
                _("APIs"), _("Produits logiciels")],
        subdivisions=[
            SubDivision("saas", "SaaS", _("Des logiciels en ligne par abonnement.")),
            SubDivision("applications", "Applications", _("Des applications web conçues pour vos besoins.")),
            SubDivision("developer-tools", "Developer Tools", _("Des outils qui accélèrent le travail des développeurs.")),
            SubDivision("apis", "APIs", _("Des API fiables pour connecter vos services.")),
        ],
        menu=[
            MenuItem(_("SaaS"), "catalog:products", _("Des logiciels en ligne par abonnement."), "cloud"),
            MenuItem(_("Applications"), "solutions:home", _("Des applications web sur mesure."), "software"),
            MenuItem(_("Outils pour développeurs"), "catalog:products", _("API et outils qui accélèrent le développement."), "terminal"),
            MenuItem(_("Tous les produits"), "catalog:products", _("Le catalogue complet de Batch Software."), "layers"),
        ],
    ),
    Division.AUTOMATION: DivisionInfo(
        code="automation", name="Batch Automation", icon="automation", color="automation", url_name="automation:home",
        tagline=_("Workflows, intégrations et automatisation avec l'IA"),
        description=_("Automatisez les tâches répétitives et connectez vos services entre eux, avec ou sans IA."),
        offers=[_("Automatisation des processus"), _("Workflows"), _("Intégrations"), _("Automatisation avec IA"),
                _("Automatisation des tâches répétitives"), _("Connexion entre différents services")],
        subdivisions=[
            SubDivision("workflows", "Workflow Automation", _("Des enchaînements d'actions déclenchés automatiquement.")),
            SubDivision("business", "Business Automation", _("Vos processus d'entreprise, sans saisie manuelle.")),
            SubDivision("ai", "AI Automation", _("Des automatisations qui comprennent et décident grâce à l'IA.")),
        ],
        menu=[
            MenuItem(_("Workflows"), "automation:workflows", _("Déclencheurs, conditions et actions."), "branch"),
            MenuItem(_("Intégrations"), "automation:integrations", _("Courriel, Slack, CRM, API et plus."), "link"),
            MenuItem(_("Automatisation IA"), "automation:solutions", _("Des automatisations qui comprennent et décident."), "zap"),
        ],
    ),
    Division.ACADEMY: DivisionInfo(
        code="academy", name="Batch Academy", icon="academy", color="academy", url_name="academy:home",
        tagline=_("Formations en programmation, IA, DevOps et automatisation"),
        description=_("Des formations pratiques, des parcours professionnels et des projets concrets pour apprendre à coder."),
        offers=[_("Formation Python"), _("Formation Django"), _("Formation IA"), _("Formation DevOps"),
                _("Formation automatisation"), _("Formation programmation"), _("Parcours professionnels"), _("Projets pratiques")],
        subdivisions=[
            SubDivision("programming", "Programming", _("Les bases solides de la programmation.")),
            SubDivision("python", "Python", _("Le langage le plus utilisé en IA et en automatisation.")),
            SubDivision("django", "Django", _("Créer des applications web professionnelles.")),
            SubDivision("ai", "AI", _("Comprendre et utiliser l'intelligence artificielle.")),
            SubDivision("devops", "DevOps", _("Déployer, automatiser et surveiller des applications.")),
            SubDivision("automation", "Automation", _("Automatiser son travail avec du code.")),
        ],
        menu=[
            MenuItem(_("Formations"), "courses:list", _("Python, Django, IA, DevOps et plus."), "book"),
            MenuItem(_("Parcours"), "learning:paths", _("Des suites de cours vers un métier."), "progress"),
            MenuItem(_("Certificats"), "academy:certificates", _("Des certificats vérifiables en ligne."), "award"),
            MenuItem(_("Sessions avec un formateur"), "cohortes:liste", _("En petit groupe, à places limitées."), "user"),
        ],
    ),
}


def division(code):
    """Informations d'une division à partir de son code (« ai », « software »…)."""
    return DIVISIONS[Division(code)]


def all_divisions():
    return [DIVISIONS[d] for d in Division]
