"""AI Studio URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("portfolios/<uuid:pk>/ai/generate/", views.AIGenerateView.as_view(), name="ai-generate"),
    path("ai/jobs/<uuid:job_id>/", views.AIJobStatusView.as_view(), name="ai-job-status"),
]
