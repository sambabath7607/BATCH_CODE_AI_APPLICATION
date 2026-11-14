from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import render

from core.divisions import Division, division

from . import services
from .models import Product


def home(request):
    """Page de la division Batch Software."""
    return render(request, "catalog/home.html", {
        "division": division(Division.SOFTWARE),
        "featured": services.featured_products(Division.SOFTWARE),
        "products": services.list_products(Division.SOFTWARE)[:9],
    })


def products(request):
    """Tous les produits logiciels, avec filtres (type, catégorie, recherche) et pagination."""
    product_type = request.GET.get("type", "")
    category = request.GET.get("categorie", "")
    query = request.GET.get("q", "").strip()[:80]
    qs = services.list_products(Division.SOFTWARE, product_type or None, category or None, query or None)
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "catalog/products.html", {
        "division": division(Division.SOFTWARE), "page": page, "types": Product.Type.choices,
        "categories": services.categories_with_products(Division.SOFTWARE),
        "current_type": product_type, "current_category": category, "query": query,
    })


def detail(request, slug):
    """Fiche d'un produit. Les brouillons ne sont visibles que par l'équipe."""
    try:
        product = services.product_detail(slug, include_drafts=request.user.is_authenticated and request.user.has_role("staff"))
    except Product.DoesNotExist:
        raise Http404
    return render(request, "catalog/product_detail.html", {
        "division": division(product.division), "product": product,
        "plans": getattr(product, "active_plans", []), "docs": getattr(product, "published_docs", []),
    })
