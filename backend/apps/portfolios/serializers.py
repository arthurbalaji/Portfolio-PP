"""Portfolio serializers."""
from rest_framework import serializers
from .models import Portfolio, PortfolioVersion, Template, Asset


class TemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Template
        fields = ["id", "name", "slug", "category", "preview_image_url", "base_structure", "is_active"]


class PortfolioSerializer(serializers.ModelSerializer):
    template = TemplateSerializer(read_only=True)
    subdomain = serializers.SerializerMethodField()

    class Meta:
        model = Portfolio
        fields = [
            "id", "name", "status", "template", "theme_config",
            "content", "seo", "subdomain", "published_at",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "published_at", "created_at", "updated_at"]

    def get_subdomain(self, obj):
        domain = getattr(obj, "domain", None)
        if domain:
            return domain.subdomain
        return None


class PortfolioCreateSerializer(serializers.ModelSerializer):
    template_id = serializers.IntegerField(required=False)

    class Meta:
        model = Portfolio
        fields = ["name", "template_id", "theme_config", "seo"]

    def validate(self, attrs):
        user = self.context["request"].user
        from apps.billing.models import Subscription
        try:
            sub = Subscription.objects.select_related("plan").get(user=user)
            max_portfolios = sub.plan.max_portfolios + user.extra_portfolio_slots
            current_count = Portfolio.objects.filter(owner=user).exclude(status="archived").count()
            if current_count >= max_portfolios:
                raise serializers.ValidationError(
                    f"Portfolio limit reached ({max_portfolios}). Upgrade your plan or buy extra slots."
                )
        except Subscription.DoesNotExist:
            pass
        return attrs

    def create(self, validated_data):
        template_id = validated_data.pop("template_id", None)
        portfolio = Portfolio.objects.create(
            owner=self.context["request"].user,
            template_id=template_id,
            **validated_data,
        )
        return portfolio


class PortfolioUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ["name", "theme_config", "content", "seo"]


class PortfolioVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioVersion
        fields = ["id", "version_number", "content_snapshot", "created_by", "created_at"]


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = ["id", "file_url", "kind", "created_at"]
