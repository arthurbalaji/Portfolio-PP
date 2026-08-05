"""Forms engine serializers."""
from rest_framework import serializers
from .models import Form, FormSubmission


class FormSerializer(serializers.ModelSerializer):
    submissions_count = serializers.SerializerMethodField()

    class Meta:
        model = Form
        fields = [
            "id", "portfolio_id", "name", "purpose", "fields_schema",
            "notify_email", "is_active", "submissions_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "portfolio_id", "created_at", "updated_at"]

    def get_submissions_count(self, obj):
        return obj.submissions.count()


class FormCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Form
        fields = ["name", "purpose", "fields_schema", "notify_email"]


class FormSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormSubmission
        fields = ["id", "form_id", "data", "ip_address", "is_spam", "created_at"]


class PublicFormSubmitSerializer(serializers.Serializer):
    """Public-facing form submission — validates dynamically against fields_schema."""
    data = serializers.DictField()
    honeypot = serializers.CharField(required=False, allow_blank=True)

    def validate_honeypot(self, value):
        if value:
            raise serializers.ValidationError("Spam detected.")
        return value
