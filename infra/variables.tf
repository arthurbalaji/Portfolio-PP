# ──────────────────────────────────────
# Terraform variables
# ──────────────────────────────────────

variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "asia-south1"
}

variable "domain" {
  description = "Primary domain (e.g. proudlypresents.in)"
  type        = string
  default     = "proudlypresents.in"
}

variable "environment" {
  description = "Environment name (staging, production)"
  type        = string
  default     = "production"
}

# ─── Cloud SQL ───
variable "db_tier" {
  description = "Cloud SQL machine tier"
  type        = string
  default     = "db-f1-micro"
}

# ─── Cloud Run ───
variable "api_min_instances" {
  description = "Minimum instances for API service (0 = allow cold starts)"
  type        = number
  default     = 1
}

variable "renderer_min_instances" {
  description = "Minimum instances for renderer service"
  type        = number
  default     = 0
}

# ─── Container images (set by CI/CD) ───
variable "api_image" {
  description = "Docker image for API Cloud Run service"
  type        = string
  default     = "asia-south1-docker.pkg.dev/PROJECT/proudlypresents/api:latest"
}

variable "worker_image" {
  description = "Docker image for Worker Cloud Run service"
  type        = string
  default     = "asia-south1-docker.pkg.dev/PROJECT/proudlypresents/worker:latest"
}

variable "renderer_image" {
  description = "Docker image for Renderer Cloud Run service"
  type        = string
  default     = "asia-south1-docker.pkg.dev/PROJECT/proudlypresents/renderer:latest"
}
