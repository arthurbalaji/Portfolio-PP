# ─── Cloud DNS ───

resource "google_dns_managed_zone" "main" {
  name        = "proudlypresents-zone"
  project     = var.project_id
  dns_name    = "${var.domain}."
  description = "DNS zone for ${var.domain}"
}

# Root domain → LB
resource "google_dns_record_set" "root" {
  name         = "${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

# www → LB
resource "google_dns_record_set" "www" {
  name         = "www.${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

# API subdomain → LB
resource "google_dns_record_set" "api" {
  name         = "api.${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

# Dashboard → LB
resource "google_dns_record_set" "portfolio" {
  name         = "portfolio.${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

# Wildcard → LB (all portfolio subdomains)
resource "google_dns_record_set" "wildcard" {
  name         = "*.${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

# CNAME target for custom domains
resource "google_dns_record_set" "cname_target" {
  name         = "cname.${var.domain}."
  project      = var.project_id
  managed_zone = google_dns_managed_zone.main.name
  type         = "A"
  ttl          = 300
  rrdatas      = [var.lb_ip]
}

variable "project_id" { type = string }
variable "domain" { type = string }
variable "lb_ip" { type = string }

output "zone_name" {
  value = google_dns_managed_zone.main.name
}

output "nameservers" {
  value = google_dns_managed_zone.main.name_servers
}
