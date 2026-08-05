"""Forms engine views — CRUD, public submission, CSV export."""
import csv
import io

from django.http import HttpResponse
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import ScopedRateThrottle

from apps.portfolios.models import Portfolio
from .models import Form, FormSubmission
from .serializers import (
    FormSerializer,
    FormCreateSerializer,
    FormSubmissionSerializer,
    PublicFormSubmitSerializer,
)


class FormListCreateView(generics.ListCreateAPIView):
    """List or create forms for a portfolio."""

    def get_serializer_class(self):
        if self.request.method == "POST":
            return FormCreateSerializer
        return FormSerializer

    def get_queryset(self):
        return Form.objects.filter(
            portfolio_id=self.kwargs["portfolio_id"],
            portfolio__owner=self.request.user,
        )

    def perform_create(self, serializer):
        portfolio = Portfolio.objects.get(
            pk=self.kwargs["portfolio_id"], owner=self.request.user
        )
        serializer.save(portfolio=portfolio)


class FormDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, or delete a form."""
    serializer_class = FormSerializer

    def get_queryset(self):
        return Form.objects.filter(
            portfolio_id=self.kwargs["portfolio_id"],
            portfolio__owner=self.request.user,
        )

    lookup_field = "pk"
    lookup_url_kwarg = "form_id"


class FormSubmissionListView(generics.ListAPIView):
    """List submissions for a form (owner-only)."""
    serializer_class = FormSubmissionSerializer

    def get_queryset(self):
        return FormSubmission.objects.filter(
            form_id=self.kwargs["form_id"],
            form__portfolio_id=self.kwargs["portfolio_id"],
            form__portfolio__owner=self.request.user,
        )


class FormSubmissionExportView(APIView):
    """Export form submissions as CSV (plan-gated)."""

    def get(self, request, portfolio_id, form_id):
        # Check plan allows export
        from apps.billing.models import Subscription
        try:
            sub = Subscription.objects.select_related("plan").get(user=request.user)
            if not sub.plan.allows_form_export:
                return Response(
                    {"error": "CSV export requires a Growth or Pro plan."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        except Subscription.DoesNotExist:
            return Response({"error": "No active subscription."}, status=403)

        submissions = FormSubmission.objects.filter(
            form_id=form_id,
            form__portfolio_id=portfolio_id,
            form__portfolio__owner=request.user,
        ).order_by("-created_at")

        if not submissions.exists():
            return Response({"error": "No submissions found."}, status=404)

        # Build CSV
        output = io.StringIO()
        first = submissions.first()
        fieldnames = ["submitted_at"] + list(first.data.keys()) + ["ip_address", "is_spam"]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()

        for sub in submissions:
            row = {"submitted_at": sub.created_at.isoformat(), **sub.data}
            row["ip_address"] = sub.ip_address or ""
            row["is_spam"] = sub.is_spam
            writer.writerow(row)

        response = HttpResponse(output.getvalue(), content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="submissions_{form_id}.csv"'
        return response


class PublicFormSubmitView(APIView):
    """Public endpoint for submitting a form (no auth, rate-limited)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_form_submit"

    def post(self, request, form_id):
        serializer = PublicFormSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            form = Form.objects.select_related("portfolio").get(pk=form_id, is_active=True)
        except Form.DoesNotExist:
            return Response({"error": "Form not found."}, status=404)

        if form.portfolio.status != "published":
            return Response({"error": "Portfolio not published."}, status=404)

        submission = FormSubmission.objects.create(
            form=form,
            portfolio=form.portfolio,
            data=serializer.validated_data["data"],
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )

        # TODO: Celery task to email portfolio owner if form.notify_email

        return Response(
            {"success": True, "message": "Form submitted successfully."},
            status=status.HTTP_201_CREATED,
        )

    def _get_client_ip(self, request):
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        if xff:
            return xff.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")
