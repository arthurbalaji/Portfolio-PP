"""Auth views — signup, login (JWT), profile, Google OAuth."""
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

from .serializers import (
    SignupSerializer,
    UserSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer,
    GoogleAuthSerializer,
)

User = get_user_model()


class SignupView(generics.CreateAPIView):
    """Register a new user and return JWT tokens."""

    serializer_class = SignupSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "success": True,
                "user": UserSerializer(user).data,
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    """Login with email + password, returns JWT."""

    permission_classes = [permissions.AllowAny]


class TokenRefreshAPIView(TokenRefreshView):
    """Refresh access token."""

    permission_classes = [permissions.AllowAny]


class ProfileView(generics.RetrieveUpdateAPIView):
    """Get or update current user profile."""

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    """Change the current user's password."""

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response({"success": True, "message": "Password updated."})


class GoogleAuthView(APIView):
    """
    Exchange a Google ID token (from Google Sign-In on the frontend)
    for a JWT pair. Creates the user if they don't exist.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests
        from django.conf import settings

        try:
            idinfo = id_token.verify_oauth2_token(
                serializer.validated_data["credential"],
                google_requests.Request(),
                settings.GOOGLE_OAUTH_CLIENT_ID,
            )
        except ValueError:
            return Response(
                {"success": False, "error": "Invalid Google token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        email = idinfo.get("email")
        name = idinfo.get("name", email.split("@")[0])

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "full_name": name,
                "is_email_verified": True,
                "auth_provider": "google",
            },
        )

        if not created and user.auth_provider != "google":
            # User exists with email auth — link Google
            user.auth_provider = "google"
            user.is_email_verified = True
            user.save(update_fields=["auth_provider", "is_email_verified"])

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "success": True,
                "user": UserSerializer(user).data,
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                },
                "created": created,
            }
        )


class PasswordResetRequestView(APIView):
    """Request a password reset email (stub for MVP)."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email")
        if email and User.objects.filter(email=email).exists():
            # TODO: Send password reset email via Celery
            pass
        # Always return success to prevent email enumeration
        return Response(
            {
                "success": True,
                "message": "If that email exists, a reset link has been sent.",
            }
        )
