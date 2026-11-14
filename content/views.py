from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from core.divisions import Division

from .markdown import render as render_markdown
from .models import BlogPost, DocumentationPage


def blog(request):
    posts = BlogPost.objects.published().select_related("author")
    division = request.GET.get("division", "")
    if division in Division.values:
        posts = posts.filter(division=division)
    page = Paginator(posts, 12).get_page(request.GET.get("page"))
    return render(request, "content/blog.html", {"page": page, "current_division": division})


def post(request, slug):
    qs = BlogPost.objects.select_related("author")
    post = get_object_or_404(qs if request.user.is_authenticated and request.user.has_role("staff") else qs.published(), slug=slug)
    related = BlogPost.objects.published().filter(division=post.division).exclude(pk=post.pk)[:3]
    return render(request, "content/post.html", {"post": post, "body": render_markdown(post.body), "related": related})


def _sections():
    pages = DocumentationPage.objects.filter(is_published=True).only("title", "slug", "section", "position", "summary")
    sections = {}
    for page in pages:
        sections.setdefault(page.section, []).append(page)
    return sections


def docs(request):
    return render(request, "content/docs.html", {"sections": _sections()})


def doc(request, section, slug):
    page = get_object_or_404(DocumentationPage.objects.select_related("product", "parent"), section=section, slug=slug)
    if not page.is_published and not (request.user.is_authenticated and request.user.has_role("staff")):
        raise Http404
    return render(request, "content/doc.html", {"page": page, "body": render_markdown(page.body), "sections": _sections()})
