from django.contrib import admin
from .models import Domain


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("subdomain", "portfolio", "custom_domain", "custom_domain_status", "created_at")
    list_filter = ("custom_domain_status",)
    search_fields = ("subdomain", "custom_domain")
