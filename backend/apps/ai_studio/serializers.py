"""AI Studio serializers."""
from rest_framework import serializers
from .models import AIGenerationJob


class AIGenerationJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIGenerationJob
        fields = [
            "id", "portfolio_id", "job_type", "input_preferences",
            "status", "model_used", "tokens_charged",
            "error_message", "started_at", "completed_at", "created_at",
        ]


class AIGenerateRequestSerializer(serializers.Serializer):
    """Request to generate portfolio content via AI."""
    preferences = serializers.DictField(help_text="User preferences: role, tone, sections, etc.")
    mode = serializers.ChoiceField(choices=["create", "update_section", "regenerate_theme", "full_regenerate"])
    section = serializers.CharField(required=False, help_text="Section to update (if mode=update_section)")
