"""Blog et documentation. Le corps est écrit en Markdown simple (titres, listes, code, liens) et rendu
sans HTML brut (voir content/markdown.py) : pas de risque XSS même si un rédacteur colle du HTML."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from core.divisions import Division
from core.validators import ImageUploadValidator


def _unique_slug(model, instance, value, max_length=200, **scope):
    base = slugify(value)[:max_length - 4] or "page"
    slug, n = base, 2
    while model.objects.filter(slug=slug, **scope).exclude(pk=instance.pk).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


class BlogPostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=BlogPost.Status.PUBLISHED, published_at__lte=timezone.now())


class BlogPost(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", _("Brouillon")
        PUBLISHED = "published", _("Publié")

    title = models.CharField(_("Titre"), max_length=200)
    slug = models.SlugField(max_length=210, unique=True, blank=True)
    division = models.CharField(_("Division"), max_length=12, choices=Division.choices, blank=True, db_index=True)
    excerpt = models.CharField(_("Résumé"), max_length=300, blank=True)
    body = models.TextField(_("Contenu (Markdown)"))
    cover = models.ImageField(_("Image de couverture"), upload_to="blog/", blank=True, validators=[ImageUploadValidator(5)])
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="blog_posts",
                               verbose_name=_("Auteur"))
    status = models.CharField(_("Statut"), max_length=10, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(_("Publié le"), null=True, blank=True, db_index=True)
    seo_title = models.CharField(_("Titre SEO"), max_length=70, blank=True)
    seo_description = models.CharField(_("Description SEO"), max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BlogPostQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at", "-created_at"]
        verbose_name = _("article")
        verbose_name_plural = _("articles du blog")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(BlogPost, self, self.title)
        if self.status == self.Status.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("content:post", args=[self.slug])

    def __str__(self):
        return self.title


class DocumentationPage(models.Model):
    title = models.CharField(_("Titre"), max_length=200)
    slug = models.SlugField(max_length=210, blank=True)
    section = models.SlugField(_("Section"), max_length=60, default="guide",
                               help_text=_("Regroupe les pages : guide, api, academy, ai, automation, produit…"))
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.SET_NULL, related_name="doc_pages",
                                verbose_name=_("Produit"))
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children",
                               verbose_name=_("Page parente"))
    summary = models.CharField(_("Résumé"), max_length=300, blank=True)
    body = models.TextField(_("Contenu (Markdown)"))
    position = models.PositiveSmallIntegerField(_("Position"), default=0)
    is_published = models.BooleanField(_("Publiée"), default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["section", "position", "title"]
        verbose_name = _("page de documentation")
        verbose_name_plural = _("pages de documentation")
        constraints = [models.UniqueConstraint(fields=["section", "slug"], name="unique_doc_slug_per_section")]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(DocumentationPage, self, self.title, section=self.section)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("content:doc", args=[self.section, self.slug])

    def __str__(self):
        return f"{self.section} / {self.title}"
