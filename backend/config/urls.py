"""URL configuration for ProudlyPresents.in API."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from health import healthz

urlpatterns = [
    # Health check (no auth, used by Cloud Run probes)
    path("healthz/", healthz, name="healthz"),

    path("admin/", admin.site.urls),

    # ─── Auth ───
    path("api/auth/", include("apps.accounts.urls")),

    # ─── Portfolios ───
    path("api/", include("apps.portfolios.urls")),

    # ─── Domains ───
    path("api/", include("apps.domains.urls")),

    # ─── Forms ───
    path("api/", include("apps.forms_engine.urls")),

    # ─── Billing ───
    path("api/billing/", include("apps.billing.urls")),

    # ─── AI Studio ───
    path("api/", include("apps.ai_studio.urls")),

    # ─── Analytics ───
    path("api/", include("apps.analytics.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    try:
        import debug_toolbar
        urlpatterns += [path("__debug__/", include(debug_toolbar.urls))]
    except ImportError:
        pass
