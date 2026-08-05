# ─── Artifact Registry ───

resource "google_artifact_registry_repository" "docker" {
  repository_id = "proudlypresents"
  project       = var.project_id
  location      = var.region
  format        = "DOCKER"
  description   = "Docker images for ProudlyPresents.in services"
}

variable "project_id" { type = string }
variable "region" { type = string }

output "repository_url" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.docker.repository_id}"
}
