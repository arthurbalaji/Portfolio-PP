from django.contrib import admin
from .models import AIGenerationJob


@admin.register(AIGenerationJob)
class AIGenerationJobAdmin(admin.ModelAdmin):
    list_display = ("id", "portfolio", "user", "job_type", "status", "tokens_charged", "created_at")
    list_filter = ("status", "job_type")
