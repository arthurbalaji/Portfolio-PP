# ─── Secret Manager ───
# Creates the secret *containers*. Values are populated manually or by CI.

locals {
  secrets = [
    "django-secret-key",
    "database-url",
    "database-password",
    "razorpay-key-id",
    "razorpay-key-secret",
    "razorpay-webhook-secret",
    "google-oauth-client-id",
    "google-oauth-client-secret",
    "sentry-dsn",
  ]
}

resource "google_secret_manager_secret" "secrets" {
  for_each  = toset(local.secrets)
  secret_id = each.value
  project   = var.project_id

  replication {
    auto {}
  }
}

variable "project_id" { type = string }

output "django_secret_key_id" {
  value = google_secret_manager_secret.secrets["django-secret-key"].id
}

output "database_url_id" {
  value = google_secret_manager_secret.secrets["database-url"].id
}

output "razorpay_key_id_id" {
  value = google_secret_manager_secret.secrets["razorpay-key-id"].id
}

output "razorpay_secret_id" {
  value = google_secret_manager_secret.secrets["razorpay-key-secret"].id
}

output "razorpay_webhook_id" {
  value = google_secret_manager_secret.secrets["razorpay-webhook-secret"].id
}
