# ─── IAM — Service Accounts ───

# API service account
resource "google_service_account" "api" {
  account_id   = "pp-api-sa"
  display_name = "ProudlyPresents API Service Account"
  project      = var.project_id
}

# Worker service account
resource "google_service_account" "worker" {
  account_id   = "pp-worker-sa"
  display_name = "ProudlyPresents Worker Service Account"
  project      = var.project_id
}

# Renderer service account
resource "google_service_account" "renderer" {
  account_id   = "pp-renderer-sa"
  display_name = "ProudlyPresents Renderer Service Account"
  project      = var.project_id
}

# GitHub Actions service account
resource "google_service_account" "github_actions" {
  account_id   = "pp-github-actions"
  display_name = "GitHub Actions CI/CD"
  project      = var.project_id
}

# ─── IAM Bindings ───

# API SA roles
resource "google_project_iam_member" "api_roles" {
  for_each = toset([
    "roles/cloudsql.client",
    "roles/secretmanager.secretAccessor",
    "roles/storage.objectAdmin",
    "roles/aiplatform.user",
  ])

  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.api.email}"
}

# Worker SA roles
resource "google_project_iam_member" "worker_roles" {
  for_each = toset([
    "roles/cloudsql.client",
    "roles/secretmanager.secretAccessor",
    "roles/storage.objectAdmin",
    "roles/aiplatform.user",
  ])

  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.worker.email}"
}

# Renderer SA roles (read-only)
resource "google_project_iam_member" "renderer_roles" {
  for_each = toset([
    "roles/secretmanager.secretAccessor",
  ])

  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.renderer.email}"
}

# GitHub Actions SA roles
resource "google_project_iam_member" "github_roles" {
  for_each = toset([
    "roles/artifactregistry.writer",
    "roles/run.admin",
    "roles/storage.admin",
    "roles/iam.serviceAccountUser",
    "roles/cloudsql.client",
    "roles/secretmanager.secretAccessor",
  ])

  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.github_actions.email}"
}

variable "project_id" { type = string }

output "api_sa_email" {
  value = google_service_account.api.email
}

output "worker_sa_email" {
  value = google_service_account.worker.email
}

output "renderer_sa_email" {
  value = google_service_account.renderer.email
}

output "github_actions_sa_email" {
  value = google_service_account.github_actions.email
}
