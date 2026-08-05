"""Health check endpoint for Cloud Run probes."""
from django.http import JsonResponse
from django.db import connection


def healthz(request):
    """Returns 200 if the app is healthy and can reach the database."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({"status": "ok", "db": "connected"})
    except Exception as e:
        return JsonResponse(
            {"status": "error", "db": str(e)},
            status=503,
        )
