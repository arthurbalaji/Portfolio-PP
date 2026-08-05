# ─── Cloud Run services: api, worker, renderer ───

# ─── API Service ───
resource "google_cloud_run_v2_service" "api" {
  name     = "pp-api"
  project  = var.project_id
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = var.api_sa_email

    scaling {
      min_instance_count = var.api_min_instances
      max_instance_count = 10
    }

    vpc_access {
      connector = var.vpc_connector_id
      egress    = "PRIVATE_RANGES_ONLY"
    }

    containers {
      image = var.api_image

      ports {
        container_port = 8000
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle = true
      }

      env {
        name  = "DJANGO_SETTINGS_MODULE"
        value = "config.settings.prod"
      }
      env {
        name  = "DJANGO_ALLOWED_HOSTS"
        value = "*"
      }
      env {
        name  = "DJANGO_CORS_ALLOWED_ORIGINS"
        value = "https://portfolio.${var.domain},https://${var.domain}"
      }
      env {
        name  = "DASHBOARD_URL"
        value = "https://portfolio.${var.domain}"
      }
      env {
        name  = "RENDERER_URL"
        value = "https://${var.domain}"
      }
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "VERTEX_AI_LOCATION"
        value = var.region
      }
      env {
        name  = "GCS_BUCKET_NAME"
        value = "proudlypresents-assets"
      }
      env {
        name  = "CELERY_BROKER_URL"
        value = "redis://${var.redis_host}:${var.redis_port}/1"
      }

      # Secrets mounted as env vars
      env {
        name = "DJANGO_SECRET_KEY"
        value_source {
          secret_key_ref {
            secret  = var.secret_django_key_id
            version = "latest"
          }
        }
      }
      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = var.secret_database_url_id
            version = "latest"
          }
        }
      }
      env {
        name = "RAZORPAY_KEY_ID"
        value_source {
          secret_key_ref {
            secret  = var.secret_razorpay_key_id_id
            version = "latest"
          }
        }
      }
      env {
        name = "RAZORPAY_KEY_SECRET"
        value_source {
          secret_key_ref {
            secret  = var.secret_razorpay_secret_id
            version = "latest"
          }
        }
      }
      env {
        name = "RAZORPAY_WEBHOOK_SECRET"
        value_source {
          secret_key_ref {
            secret  = var.secret_razorpay_webhook_id
            version = "latest"
          }
        }
      }

      # Cloud SQL via unix socket
      volume_mounts {
        name       = "cloudsql"
        mount_path = "/cloudsql"
      }

      startup_probe {
        http_get {
          path = "/healthz/"
        }
        initial_delay_seconds = 5
        period_seconds        = 10
        failure_threshold     = 3
      }

      liveness_probe {
        http_get {
          path = "/healthz/"
        }
        period_seconds = 30
      }
    }

    volumes {
      name = "cloudsql"
      cloud_sql_instance {
        instances = [var.cloud_sql_connection]
      }
    }
  }

  traffic {
    percent = 100
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
  }
}

# Allow unauthenticated access to API (JWT handles auth at app level)
resource "google_cloud_run_v2_service_iam_member" "api_public" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# ─── Worker Service (no HTTP ingress) ───
resource "google_cloud_run_v2_service" "worker" {
  name     = "pp-worker"
  project  = var.project_id
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_ONLY"

  template {
    service_account = var.worker_sa_email

    scaling {
      min_instance_count = 1
      max_instance_count = 5
    }

    vpc_access {
      connector = var.vpc_connector_id
      egress    = "PRIVATE_RANGES_ONLY"
    }

    containers {
      image   = var.worker_image
      command = ["celery"]
      args    = ["-A", "celery_app", "worker", "--loglevel=info", "--concurrency=2"]

      resources {
        limits = {
          cpu    = "1"
          memory = "1Gi"
        }
        cpu_idle = false  # Workers need dedicated CPU
      }

      env {
        name  = "DJANGO_SETTINGS_MODULE"
        value = "config.settings.prod"
      }
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "VERTEX_AI_LOCATION"
        value = var.region
      }
      env {
        name  = "GCS_BUCKET_NAME"
        value = "proudlypresents-assets"
      }
      env {
        name  = "CELERY_BROKER_URL"
        value = "redis://${var.redis_host}:${var.redis_port}/1"
      }

      env {
        name = "DJANGO_SECRET_KEY"
        value_source {
          secret_key_ref {
            secret  = var.secret_django_key_id
            version = "latest"
          }
        }
      }
      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = var.secret_database_url_id
            version = "latest"
          }
        }
      }
      env {
        name = "RAZORPAY_KEY_ID"
        value_source {
          secret_key_ref {
            secret  = var.secret_razorpay_key_id_id
            version = "latest"
          }
        }
      }
      env {
        name = "RAZORPAY_KEY_SECRET"
        value_source {
          secret_key_ref {
            secret  = var.secret_razorpay_secret_id
            version = "latest"
          }
        }
      }

      volume_mounts {
        name       = "cloudsql"
        mount_path = "/cloudsql"
      }
    }

    volumes {
      name = "cloudsql"
      cloud_sql_instance {
        instances = [var.cloud_sql_connection]
      }
    }
  }

  traffic {
    percent = 100
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
  }
}

# ─── Renderer Service ───
resource "google_cloud_run_v2_service" "renderer" {
  name     = "pp-renderer"
  project  = var.project_id
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = var.renderer_sa_email

    scaling {
      min_instance_count = var.renderer_min_instances
      max_instance_count = 20
    }

    containers {
      image = var.renderer_image

      ports {
        container_port = 3000
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
        cpu_idle = true
      }

      env {
        name  = "API_URL"
        value = google_cloud_run_v2_service.api.uri
      }
      env {
        name  = "NEXT_PUBLIC_API_URL"
        value = "https://api.${var.domain}"
      }
      env {
        name  = "NODE_ENV"
        value = "production"
      }

      startup_probe {
        http_get {
          path = "/"
        }
        initial_delay_seconds = 3
        period_seconds        = 5
        failure_threshold     = 3
      }
    }
  }

  traffic {
    percent = 100
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
  }
}

resource "google_cloud_run_v2_service_iam_member" "renderer_public" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.renderer.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# ─── Variables ───
variable "project_id" { type = string }
variable "region" { type = string }
variable "domain" { type = string }

variable "api_image" { type = string }
variable "worker_image" { type = string }
variable "renderer_image" { type = string }

variable "api_sa_email" { type = string }
variable "worker_sa_email" { type = string }
variable "renderer_sa_email" { type = string }

variable "vpc_connector_id" { type = string }
variable "cloud_sql_connection" { type = string }
variable "redis_host" { type = string }
variable "redis_port" { type = number }

variable "secret_django_key_id" { type = string }
variable "secret_database_url_id" { type = string }
variable "secret_razorpay_key_id_id" { type = string }
variable "secret_razorpay_secret_id" { type = string }
variable "secret_razorpay_webhook_id" { type = string }

variable "api_min_instances" { type = number }
variable "renderer_min_instances" { type = number }

# ─── Outputs ───
output "api_service_name" {
  value = google_cloud_run_v2_service.api.name
}

output "api_url" {
  value = google_cloud_run_v2_service.api.uri
}

output "renderer_service_name" {
  value = google_cloud_run_v2_service.renderer.name
}

output "renderer_url" {
  value = google_cloud_run_v2_service.renderer.uri
}

output "worker_service_name" {
  value = google_cloud_run_v2_service.worker.name
}
