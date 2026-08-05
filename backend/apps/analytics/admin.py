from django.contrib import admin
from .models import PageViewEvent, UsageMonthlyRollup


@admin.register(UsageMonthlyRollup)
class UsageMonthlyRollupAdmin(admin.ModelAdmin):
    list_display = ("portfolio", "year_month", "page_views", "unique_visitors")
