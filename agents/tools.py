"""Registre des outils que les agents peuvent appeler. Le modèle ne fait que DEMANDER l'appel :
le code ci-dessous s'exécute sur notre serveur, en lecture seule, avec l'utilisateur de la conversation.

Ajouter un outil : écrire une fonction (contexte, paramètres) -> texte, la décorer avec @tool, puis créer
l'AgentTool correspondant dans l'administration (handler = nom de la fonction) et le cocher sur l'agent.
"""
import json
from dataclasses import dataclass

from django.utils import timezone

REGISTRY = {}


@dataclass
class ToolContext:
    user: object
    agent: object


def tool(name, description, schema=None):
    def decorator(func):
        REGISTRY[name] = {"func": func, "description": description,
                          "schema": schema or {"type": "object", "properties": {}, "additionalProperties": False}}
        return func
    return decorator


def run(name, context, params):
    entry = REGISTRY.get(name)
    if entry is None:
        raise ValueError(f"Outil inconnu : {name}")
    return entry["func"](context, params or {})


def _query_schema(description):
    return {"type": "object", "properties": {"query": {"type": "string", "description": description}},
            "required": ["query"], "additionalProperties": False}


@tool("current_datetime", "Donne la date et l'heure actuelles (fuseau de Toronto).")
def current_datetime(context, params):
    return timezone.localtime().strftime("%Y-%m-%d %H:%M (%A)")


@tool("search_courses", "Cherche des formations publiées de Batch Academy par mot-clé.", _query_schema("Mots-clés"))
def search_courses(context, params):
    from django.db.models import Q

    from courses.models import Course

    q = str(params.get("query", ""))[:80]
    courses = Course.objects.filter(is_published=True).filter(Q(title__icontains=q) | Q(subtitle__icontains=q))[:5]
    return json.dumps([{"titre": c.title, "prix": str(c.price), "lien": c.get_absolute_url()} for c in courses], ensure_ascii=False)


@tool("search_products", "Cherche des logiciels du catalogue Batch Software par mot-clé.", _query_schema("Mots-clés"))
def search_products(context, params):
    from catalog.services import list_products

    products = list_products(query=str(params.get("query", ""))[:80])[:5]
    return json.dumps([{"nom": p.name, "type": p.get_product_type_display(), "accroche": p.tagline, "lien": p.get_absolute_url()}
                       for p in products], ensure_ascii=False)


@tool("list_service_packages", "Liste les forfaits de services (prix, délai) d'une division : ai, software, automation ou academy.",
      {"type": "object", "properties": {"division": {"type": "string", "enum": ["ai", "software", "automation", "academy", ""]}},
       "additionalProperties": False})
def list_service_packages(context, params):
    from solutions.models import ServicePackage

    qs = ServicePackage.objects.filter(is_active=True)
    if params.get("division"):
        qs = qs.filter(division=params["division"])
    return json.dumps([{"forfait": p.name, "prix": str(p.price), "delai_jours": p.delivery_days, "lien": p.get_absolute_url()}
                       for p in qs[:10]], ensure_ascii=False)


@tool("my_learning_progress", "Donne la progression de l'utilisateur connecté dans ses formations.")
def my_learning_progress(context, params):
    from academy.services import progress_overview

    rows, summary = progress_overview(context.user)
    return json.dumps({"resume": summary, "cours": [{"titre": r["course"].title, "progression": r["percent"]} for r in rows[:10]]},
                      ensure_ascii=False)
