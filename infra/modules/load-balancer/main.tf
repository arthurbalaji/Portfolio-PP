# ─── Global HTTPS Load Balancer ───
# URL map routes by Host header:
#   api.domain       → Cloud Run API
#   portfolio.domain → Cloud Storage dashboard
#   *.domain         → Cloud Run Renderer

# ─── Static IP ───
resource "google_compute_global_address" "lb_ip" {
  name    = "pp-lb-ip"
  project = var.project_id
}

# ─── Serverless NEGs ───
resource "google_compute_region_network_endpoint_group" "api_neg" {
  name                  = "pp-api-neg"
  project               = var.project_id
  region                = var.region
  network_endpoint_type = "SERVERLESS"

  cloud_run {
    service = var.api_cloud_run_name
  }
}

resource "google_compute_region_network_endpoint_group" "renderer_neg" {
  name                  = "pp-renderer-neg"
  project               = var.project_id
  region                = var.region
  network_endpoint_type = "SERVERLESS"

  cloud_run {
    service = var.renderer_cloud_run_name
  }
}

# ─── Backend Services ───
resource "google_compute_backend_service" "api" {
  name    = "pp-api-backend"
  project = var.project_id

  protocol              = "HTTPS"
  load_balancing_scheme = "EXTERNAL_MANAGED"

  backend {
    group = google_compute_region_network_endpoint_group.api_neg.id
  }
}

resource "google_compute_backend_service" "renderer" {
  name    = "pp-renderer-backend"
  project = var.project_id

  protocol              = "HTTPS"
  load_balancing_scheme = "EXTERNAL_MANAGED"

  backend {
    group = google_compute_region_network_endpoint_group.renderer_neg.id
  }

  cdn_policy {
    cache_mode                   = "CACHE_ALL_STATIC"
    default_ttl                  = 3600
    max_ttl                      = 86400
    signed_url_cache_max_age_sec = 0
  }

  enable_cdn = true
}

# Dashboard SPA backend (GCS bucket)
resource "google_compute_backend_bucket" "dashboard" {
  name        = "pp-dashboard-backend"
  project     = var.project_id
  bucket_name = var.dashboard_bucket_name
  enable_cdn  = true

  cdn_policy {
    cache_mode  = "CACHE_ALL_STATIC"
    default_ttl = 3600
    max_ttl     = 86400
  }
}

# ─── URL Map ───
resource "google_compute_url_map" "main" {
  name    = "pp-url-map"
  project = var.project_id

  # Default: wildcard subdomains → renderer
  default_service = google_compute_backend_service.renderer.id

  host_rule {
    hosts        = ["api.${var.domain}"]
    path_matcher = "api-paths"
  }

  host_rule {
    hosts        = ["portfolio.${var.domain}"]
    path_matcher = "dashboard-paths"
  }

  path_matcher {
    name            = "api-paths"
    default_service = google_compute_backend_service.api.id
  }

  path_matcher {
    name            = "dashboard-paths"
    default_service = google_compute_backend_bucket.dashboard.id
  }
}

# ─── HTTPS Proxy ───
resource "google_compute_target_https_proxy" "main" {
  name             = "pp-https-proxy"
  project          = var.project_id
  url_map          = google_compute_url_map.main.id
  certificate_map  = "//certificatemanager.googleapis.com/${var.certificate_map_id}"
}

# ─── Forwarding Rule (HTTPS) ───
resource "google_compute_global_forwarding_rule" "https" {
  name        = "pp-https-forwarding"
  project     = var.project_id
  target      = google_compute_target_https_proxy.main.id
  ip_address  = google_compute_global_address.lb_ip.id
  port_range  = "443"
  ip_protocol = "TCP"

  load_balancing_scheme = "EXTERNAL_MANAGED"
}

# ─── HTTP → HTTPS redirect ───
resource "google_compute_url_map" "http_redirect" {
  name    = "pp-http-redirect"
  project = var.project_id

  default_url_redirect {
    https_redirect         = true
    redirect_response_code = "MOVED_PERMANENTLY_DEFAULT"
    strip_query            = false
  }
}

resource "google_compute_target_http_proxy" "redirect" {
  name    = "pp-http-redirect-proxy"
  project = var.project_id
  url_map = google_compute_url_map.http_redirect.id
}

resource "google_compute_global_forwarding_rule" "http_redirect" {
  name        = "pp-http-redirect-forwarding"
  project     = var.project_id
  target      = google_compute_target_http_proxy.redirect.id
  ip_address  = google_compute_global_address.lb_ip.id
  port_range  = "80"
  ip_protocol = "TCP"

  load_balancing_scheme = "EXTERNAL_MANAGED"
}

# ─── Variables ───
variable "project_id" { type = string }
variable "region" { type = string }
variable "domain" { type = string }
variable "api_cloud_run_name" { type = string }
variable "renderer_cloud_run_name" { type = string }
variable "dashboard_bucket_name" { type = string }
variable "certificate_map_id" { type = string }

# ─── Outputs ───
output "ip_address" {
  value = google_compute_global_address.lb_ip.address
}
