"""Portfolio URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("templates/", views.TemplateListView.as_view(), name="templates-list"),
    path("portfolios/", views.PortfolioListCreateView.as_view(), name="portfolios-list"),
    path("portfolios/<uuid:pk>/", views.PortfolioDetailView.as_view(), name="portfolios-detail"),
    path("portfolios/<uuid:pk>/publish/", views.PortfolioPublishView.as_view(), name="portfolios-publish"),
    path("portfolios/<uuid:pk>/unpublish/", views.PortfolioUnpublishView.as_view(), name="portfolios-unpublish"),
    path("portfolios/<uuid:pk>/versions/", views.PortfolioVersionListView.as_view(), name="portfolios-versions"),
    path("portfolios/<uuid:pk>/versions/<int:version_id>/rollback/", views.PortfolioRollbackView.as_view(), name="portfolios-rollback"),
    # Public renderer API
    path("public/portfolios/by-host/", views.PublicPortfolioByHostView.as_view(), name="public-portfolio-by-host"),
]
