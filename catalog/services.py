"""Requêtes du catalogue (optimisées : select_related / prefetch_related, pas de requêtes N+1)."""
from django.db.models import Prefetch, Q

from .models import Product, ProductCategory


def list_products(division=None, product_type=None, category=None, query=None):
    qs = Product.objects.public().with_relations()
    if division:
        qs = qs.filter(division=division)
    if product_type:
        qs = qs.filter(product_type=product_type)
    if category:
        qs = qs.filter(category__slug=category)
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(tagline__icontains=query) | Q(description__icontains=query))
    return qs


def featured_products(division=None, limit=6):
    qs = Product.objects.public().with_relations().filter(is_featured=True)
    if division:
        qs = qs.filter(division=division)
    return qs[:limit]


def categories_with_products(division=None):
    qs = ProductCategory.objects.all()
    if division:
        qs = qs.filter(division=division)
    return qs.filter(products__status__in=[Product.Status.BETA, Product.Status.LIVE]).distinct()


def _optional_prefetches():
    """Plans d'abonnement (billing) et pages de documentation (content), quand ces modules sont présents."""
    prefetches = []
    try:
        from billing.models import SubscriptionPlan

        prefetches.append(Prefetch("plans", queryset=SubscriptionPlan.objects.filter(is_active=True).order_by("position", "price"),
                                   to_attr="active_plans"))
    except ImportError:
        pass
    try:
        from content.models import DocumentationPage

        prefetches.append(Prefetch("doc_pages", queryset=DocumentationPage.objects.filter(is_published=True).order_by("position"),
                                   to_attr="published_docs"))
    except ImportError:
        pass
    return prefetches


def product_detail(slug, include_drafts=False):
    """Produit avec tout ce qu'il faut pour sa page, en un nombre fixe de requêtes."""
    qs = Product.objects.all() if include_drafts else Product.objects.public()
    return qs.select_related("category").prefetch_related("features", "images", "versions", *_optional_prefetches()).get(slug=slug)
