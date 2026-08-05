from django.contrib import admin
from .models import Form, FormSubmission


@admin.register(Form)
class FormAdmin(admin.ModelAdmin):
    list_display = ("name", "portfolio", "purpose", "is_active", "created_at")
    list_filter = ("purpose", "is_active")


@admin.register(FormSubmission)
class FormSubmissionAdmin(admin.ModelAdmin):
    list_display = ("id", "form", "is_spam", "created_at")
    list_filter = ("is_spam",)
