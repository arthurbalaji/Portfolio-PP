"""Domain serializers."""
from rest_framework import serializers
from .models import Domain


class DomainSerializer(serializers.ModelSerializer):
    full_url = serializers.SerializerMethodField()

    class Meta:
        model = Domain
        fields = [
            "id", "portfolio_id", "subdomain", "full_url",
            "custom_domain", "custom_domain_status",
            "created_at", "updated_at",
        ]

    def get_full_url(self, obj):
        return f"https://{obj.subdomain}.proudlypresents.in"


class SubdomainCheckSerializer(serializers.Serializer):
    subdomain = serializers.RegexField(
        regex=r"^[a-z0-9][a-z0-9-]{1,28}[a-z0-9]$",
        help_text="3–30 chars, lowercase alphanumeric + hyphens, no leading/trailing hyphen",
    )


class SubdomainClaimSerializer(serializers.Serializer):
    subdomain = serializers.RegexField(
        regex=r"^[a-z0-9][a-z0-9-]{1,28}[a-z0-9]$",
    )
    portfolio_id = serializers.UUIDField()


class CustomDomainSerializer(serializers.Serializer):
    custom_domain = serializers.CharField(max_length=253)
    portfolio_id = serializers.UUIDField()
