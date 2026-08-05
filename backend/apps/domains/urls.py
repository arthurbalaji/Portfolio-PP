"""Domain URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("domains/check/", views.SubdomainCheckView.as_view(), name="domain-check"),
    path("domains/claim/", views.SubdomainClaimView.as_view(), name="domain-claim"),
    path("domains/custom/", views.CustomDomainSetupView.as_view(), name="domain-custom-setup"),
    path("domains/custom/<int:pk>/status/", views.CustomDomainStatusView.as_view(), name="domain-custom-status"),
    path("domains/custom/<int:pk>/", views.CustomDomainDeleteView.as_view(), name="domain-custom-delete"),
]
