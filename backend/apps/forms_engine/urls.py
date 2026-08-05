"""Forms engine URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("portfolios/<uuid:portfolio_id>/forms/", views.FormListCreateView.as_view(), name="forms-list"),
    path("portfolios/<uuid:portfolio_id>/forms/<uuid:form_id>/", views.FormDetailView.as_view(), name="forms-detail"),
    path("portfolios/<uuid:portfolio_id>/forms/<uuid:form_id>/submissions/", views.FormSubmissionListView.as_view(), name="form-submissions"),
    path("portfolios/<uuid:portfolio_id>/forms/<uuid:form_id>/submissions/export/", views.FormSubmissionExportView.as_view(), name="form-submissions-export"),
    # Public
    path("public/forms/<uuid:form_id>/submit/", views.PublicFormSubmitView.as_view(), name="public-form-submit"),
]
