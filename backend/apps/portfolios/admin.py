from django.contrib import admin
from .models import Template, Portfolio, PortfolioVersion, Asset


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "category", "is_active")
    list_filter = ("category", "is_active")


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "template", "published_at", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "owner__email")


@admin.register(PortfolioVersion)
class PortfolioVersionAdmin(admin.ModelAdmin):
    list_display = ("portfolio", "version_number", "created_by", "created_at")


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("portfolio", "kind", "file_url", "created_at")
