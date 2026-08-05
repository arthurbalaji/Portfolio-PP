"""URL routes for accounts/auth."""
from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.SignupView.as_view(), name="auth-signup"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("token/refresh/", views.TokenRefreshAPIView.as_view(), name="auth-token-refresh"),
    path("google/", views.GoogleAuthView.as_view(), name="auth-google"),
    path("profile/", views.ProfileView.as_view(), name="auth-profile"),
    path("password/change/", views.ChangePasswordView.as_view(), name="auth-password-change"),
    path("password/reset/", views.PasswordResetRequestView.as_view(), name="auth-password-reset"),
]
