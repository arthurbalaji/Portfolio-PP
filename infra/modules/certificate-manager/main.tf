# ─── Certificate Manager — Wildcard SSL ───

resource "google_certificate_manager_dns_authorization" "main" {
  name        = "pp-dns-auth"
  project     = var.project_id
  domain      = var.domain
  description = "DNS authorization for wildcard cert"
}

# Add the DNS authorization CNAME record
resource "google_dns_record_set" "cert_dns_auth" {
  name         = google_certificate_manager_dns_authorization.main.dns_resource_record[0].name
  project      = var.project_id
  managed_zone = var.dns_zone
  type         = google_certificate_manager_dns_authorization.main.dns_resource_record[0].type
  ttl          = 300
  rrdatas      = [google_certificate_manager_dns_authorization.main.dns_resource_record[0].data]
}

# Wildcard certificate
resource "google_certificate_manager_certificate" "wildcard" {
  name        = "pp-wildcard-cert"
  project     = var.project_id
  description = "Wildcard cert for *.${var.domain}"

  managed {
    domains = [
      var.domain,
      "*.${var.domain}",
    ]
    dns_authorizations = [
      google_certificate_manager_dns_authorization.main.id,
    ]
  }
}

# Certificate map
resource "google_certificate_manager_certificate_map" "main" {
  name    = "pp-cert-map"
  project = var.project_id
}

# Map entry for wildcard
resource "google_certificate_manager_certificate_map_entry" "wildcard" {
  name         = "pp-cert-wildcard-entry"
  project      = var.project_id
  map          = google_certificate_manager_certificate_map.main.name
  hostname     = "*.${var.domain}"
  certificates = [google_certificate_manager_certificate.wildcard.id]
}

# Map entry for root domain
resource "google_certificate_manager_certificate_map_entry" "root" {
  name         = "pp-cert-root-entry"
  project      = var.project_id
  map          = google_certificate_manager_certificate_map.main.name
  hostname     = var.domain
  certificates = [google_certificate_manager_certificate.wildcard.id]
}

variable "project_id" { type = string }
variable "domain" { type = string }
variable "dns_zone" { type = string }

output "certificate_map_id" {
  value = google_certificate_manager_certificate_map.main.id
}
