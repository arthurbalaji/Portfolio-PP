"""
Development settings — SQLite/Postgres, DEBUG=True, relaxed CORS.
"""
from .base import *  # noqa: F401, F403

DEBUG = True

# Use SQLite by default for easy local dev; switch to Postgres via DATABASE_URL env var
DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
}

# Allow all origins in dev
CORS_ALLOW_ALL_ORIGINS = True

# Debug toolbar
INSTALLED_APPS += ["debug_toolbar", "django_extensions"]  # noqa: F405
MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")  # noqa: F405
INTERNAL_IPS = ["127.0.0.1"]

# Email backend — console
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Relaxed throttling for dev
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {  # noqa: F405
    "anon": "10000/hour",
    "user": "100000/hour",
    "public_form_submit": "1000/hour",
}
