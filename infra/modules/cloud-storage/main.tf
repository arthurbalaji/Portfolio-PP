# ─── Cloud Storage — Dashboard SPA + Assets ───

# Dashboard SPA bucket (static website hosting)
resource "google_storage_bucket" "dashboard" {
  name     = "${var.project_id}-dashboard-spa"
  project  = var.project_id
  location = var.region

  website {
    main_page_suffix = "index.html"
    not_found_page   = "index.html"  # SPA fallback
  }

  cors {
    origin          = ["https://portfolio.${var.domain}"]
    method          = ["GET"]
    response_header = ["*"]
    max_age_seconds = 3600
  }

  uniform_bucket_level_access = true

  force_destroy = false
}

# Public read access for dashboard bucket
resource "google_storage_bucket_iam_member" "dashboard_public" {
  bucket = google_storage_bucket.dashboard.name
  role   = "roles/storage.objectViewer"
  member = "allUsers"
}

# Portfolio assets bucket (private, signed URLs)
resource "google_storage_bucket" "assets" {
  name     = "proudlypresents-assets"
  project  = var.project_id
  location = var.region

  cors {
    origin          = ["https://portfolio.${var.domain}", "https://*.${var.domain}"]
    method          = ["GET", "PUT", "POST"]
    response_header = ["*"]
    max_age_seconds = 3600
  }

  lifecycle_rule {
    condition {
      age = 365
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  uniform_bucket_level_access = true
}

variable "project_id" { type = string }
variable "region" { type = string }
variable "domain" { type = string }

output "dashboard_bucket_name" {
  value = google_storage_bucket.dashboard.name
}

output "assets_bucket_name" {
  value = google_storage_bucket.assets.name
}
