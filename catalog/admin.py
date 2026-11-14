from django.contrib import admin

from .models import Product, ProductCategory, ProductFeature, ProductImage, ProductVersion


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "division", "position")
    list_filter = ("division",)
    prepopulated_fields = {"slug": ("name",)}


class FeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1


class VersionInline(admin.TabularInline):
    model = ProductVersion
    extra = 0


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "division", "product_type", "status", "price_from", "is_featured", "position")
    list_filter = ("division", "product_type", "status", "is_featured", "category")
    list_editable = ("status", "is_featured", "position")
    search_fields = ("name", "tagline", "description")
    prepopulated_fields = {"slug": ("name",)}
    list_select_related = ("category",)
    inlines = [FeatureInline, ImageInline, VersionInline]
    fieldsets = (
        (None, {"fields": ("name", "slug", "division", "product_type", "category", "status", "is_featured", "position")}),
        ("Présentation", {"fields": ("tagline", "description", "logo", "website_url", "docs_url", "current_version")}),
        ("Prix", {"fields": ("price_from", "pricing_note"), "description": "Les plans d'abonnement se créent dans Commerce → Plans d'abonnement."}),
        ("Référencement", {"fields": ("seo_title", "seo_description")}),
    )
