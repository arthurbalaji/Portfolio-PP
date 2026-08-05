"""Portfolio models — Portfolio, PortfolioVersion, Template, Asset."""
import uuid
from django.conf import settings
from django.db import models


class Template(models.Model):
    """Pre-defined portfolio template with variant catalog."""

    class Category(models.TextChoices):
        DEVELOPER = "developer", "Developer"
        DESIGNER = "designer", "Designer"
        PHOTOGRAPHER = "photographer", "Photographer"
        WRITER = "writer", "Writer"
        BUSINESS = "business", "Business"
        GENERIC = "generic", "Generic"

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=15, choices=Category.choices, default=Category.GENERIC)
    preview_image_url = models.URLField(blank=True)
    base_structure = models.JSONField(
        default=dict,
        help_text="Per-section variant catalog: {section: {allowed_variants: [...], prop_schema: {...}}}",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "templates"

    def __str__(self):
        return self.name


class Portfolio(models.Model):
    """A user's portfolio site."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        GENERATING = "generating", "Generating"
        PUBLISHED = "published", "Published"
        SUSPENDED = "suspended", "Suspended"
        ARCHIVED = "archived", "Archived"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="portfolios"
    )
    name = models.CharField(max_length=100, help_text="Internal label")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    template = models.ForeignKey(
        Template, on_delete=models.SET_NULL, null=True, blank=True, related_name="portfolios"
    )
    theme_config = models.JSONField(
        default=dict, blank=True,
        help_text="Colors, fonts, layout toggles",
    )
    content = models.JSONField(
        default=dict, blank=True,
        help_text="Per-section: {variant, props} pairs",
    )
    seo = models.JSONField(
        default=dict, blank=True,
        help_text="title, description, og_image",
    )
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "portfolios"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} ({self.owner.email})"


class PortfolioVersion(models.Model):
    """Versioned snapshot of portfolio content for rollback."""

    class CreatedBy(models.TextChoices):
        USER = "user", "User"
        AI = "ai", "AI"

    portfolio = models.ForeignKey(
        Portfolio, on_delete=models.CASCADE, related_name="versions"
    )
    version_number = models.PositiveIntegerField()
    content_snapshot = models.JSONField()
    created_by = models.CharField(max_length=5, choices=CreatedBy.choices, default=CreatedBy.USER)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "portfolio_versions"
        ordering = ["-version_number"]
        unique_together = ("portfolio", "version_number")


class Asset(models.Model):
    """Uploaded or generated asset for a portfolio."""

    class Kind(models.TextChoices):
        IMAGE = "image", "Image"
        RESUME_PDF = "resume_pdf", "Resume PDF"
        FAVICON = "favicon", "Favicon"
        GENERATED_IMAGE = "generated_image", "Generated Image"

    portfolio = models.ForeignKey(
        Portfolio, on_delete=models.CASCADE, related_name="assets"
    )
    file_url = models.URLField(help_text="GCS path or local media URL")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "assets"
