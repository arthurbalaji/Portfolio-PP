# ──────────────────────────────────────
# Terraform outputs
# ──────────────────────────────────────

output "load_balancer_ip" {
  description = "Global Load Balancer IP — point DNS records here"
  value       = module.load_balancer.ip_address
}

output "cloud_sql_connection" {
  description = "Cloud SQL connection name"
  value       = module.cloud_sql.connection_name
}

output "artifact_registry_url" {
  description = "Artifact Registry Docker repo URL"
  value       = module.artifact_registry.repository_url
}

output "api_url" {
  description = "Cloud Run API URL"
  value       = module.cloud_run.api_url
}

output "renderer_url" {
  description = "Cloud Run Renderer URL"
  value       = module.cloud_run.renderer_url
}

output "dashboard_bucket" {
  description = "Dashboard SPA bucket name"
  value       = module.cloud_storage.dashboard_bucket_name
}

output "assets_bucket" {
  description = "Portfolio assets bucket name"
  value       = module.cloud_storage.assets_bucket_name
}

output "dns_nameservers" {
  description = "Cloud DNS nameservers — set these at your registrar"
  value       = module.dns.nameservers
}

output "github_sa_key_instructions" {
  description = "Instructions for GitHub Actions SA"
  value       = "Run: gcloud iam service-accounts keys create key.json --iam-account=${module.iam.github_actions_sa_email}"
}
