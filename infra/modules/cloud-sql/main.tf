# ─── Cloud SQL for PostgreSQL ───

resource "google_sql_database_instance" "main" {
  name             = "proudlypresents-db"
  project          = var.project_id
  region           = var.region
  database_version = "POSTGRES_15"

  settings {
    tier              = var.db_tier
    availability_type = var.db_tier == "db-f1-micro" ? "ZONAL" : "REGIONAL"
    disk_size         = 20
    disk_autoresize   = true

    ip_configuration {
      ipv4_enabled    = false
      private_network = var.vpc_id
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = var.db_tier != "db-f1-micro"
      start_time                     = "03:00"
      backup_retention_settings {
        retained_backups = 7
      }
    }

    database_flags {
      name  = "max_connections"
      value = "100"
    }

    maintenance_window {
      day          = 7  # Sunday
      hour         = 3
      update_track = "stable"
    }
  }

  deletion_protection = true
}

resource "google_sql_database" "main" {
  name     = "proudlypresents"
  project  = var.project_id
  instance = google_sql_database_instance.main.name
}

resource "google_sql_user" "app" {
  name     = "app"
  project  = var.project_id
  instance = google_sql_database_instance.main.name
  password = random_password.db_password.result
}

resource "random_password" "db_password" {
  length  = 32
  special = false
}

# Store DB password in Secret Manager
resource "google_secret_manager_secret_version" "db_password" {
  secret      = "projects/${var.project_id}/secrets/database-password"
  secret_data = random_password.db_password.result
}

variable "project_id" { type = string }
variable "region" { type = string }
variable "db_tier" { type = string }
variable "vpc_id" { type = string }

output "connection_name" {
  value = google_sql_database_instance.main.connection_name
}

output "instance_name" {
  value = google_sql_database_instance.main.name
}

output "database_name" {
  value = google_sql_database.main.name
}

output "database_url" {
  sensitive = true
  value     = "postgres://app:${random_password.db_password.result}@//cloudsql/${google_sql_database_instance.main.connection_name}/proudlypresents"
}
