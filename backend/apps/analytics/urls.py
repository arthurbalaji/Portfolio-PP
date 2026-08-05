"""Analytics URL routes."""
from django.urls import path
from . import views

urlpatterns = [
    path("public/collect/", views.PublicCollectView.as_view(), name="analytics-collect"),
    path("portfolios/<uuid:pk>/analytics/", views.PortfolioAnalyticsView.as_view(), name="portfolio-analytics"),
]
