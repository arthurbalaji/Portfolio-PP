# ──────────────────────────────────────────────────
# Terraform root — ProudlyPresents.in GCP deployment
# ──────────────────────────────────────────────────

terraform {
  required_version = ">= 1.5"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.30"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 5.30"
    }
  }

  backend "gcs" {
    bucket = "proudlypresents-tfstate"
    prefix = "terraform/state"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

provider "google-beta" {
  project = var.project_id
  region  = var.region
}

# ─── Enable required APIs ───
resource "google_project_service" "apis" {
  for_each = toset([
    "run.googleapis.com",
    "sqladmin.googleapis.com",
    "redis.googleapis.com",
    "secretmanager.googleapis.com",
    "artifactregistry.googleapis.com",
    "compute.googleapis.com",
    "certificatemanager.googleapis.com",
    "dns.googleapis.com",
    "vpcaccess.googleapis.com",
    "iam.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "aiplatform.googleapis.com",
    "storage.googleapis.com",
  ])

  service            = each.value
  disable_on_destroy = false
}

# ─── Modules ───
module "vpc" {
  source     = "./modules/vpc"
  project_id = var.project_id
  region     = var.region

  depends_on = [google_project_service.apis]
}

module "artifact_registry" {
  source     = "./modules/artifact-registry"
  project_id = var.project_id
  region     = var.region

  depends_on = [google_project_service.apis]
}

module "secret_manager" {
  source     = "./modules/secret-manager"
  project_id = var.project_id

  depends_on = [google_project_service.apis]
}

module "iam" {
  source     = "./modules/iam"
  project_id = var.project_id

  depends_on = [google_project_service.apis]
}

module "cloud_sql" {
  source     = "./modules/cloud-sql"
  project_id = var.project_id
  region     = var.region
  db_tier    = var.db_tier
  vpc_id     = module.vpc.vpc_id

  depends_on = [google_project_service.apis, module.vpc]
}

module "memorystore" {
  source     = "./modules/memorystore"
  project_id = var.project_id
  region     = var.region
  vpc_id     = module.vpc.vpc_id

  depends_on = [google_project_service.apis, module.vpc]
}

module "cloud_storage" {
  source     = "./modules/cloud-storage"
  project_id = var.project_id
  region     = var.region
  domain     = var.domain

  depends_on = [google_project_service.apis]
}

module "cloud_run" {
  source     = "./modules/cloud-run"
  project_id = var.project_id
  region     = var.region

  api_image      = var.api_image
  worker_image   = var.worker_image
  renderer_image = var.renderer_image

  api_sa_email      = module.iam.api_sa_email
  worker_sa_email   = module.iam.worker_sa_email
  renderer_sa_email = module.iam.renderer_sa_email

  vpc_connector_id       = module.vpc.connector_id
  cloud_sql_connection   = module.cloud_sql.connection_name
  redis_host             = module.memorystore.host
  redis_port             = module.memorystore.port

  secret_django_key_id         = module.secret_manager.django_secret_key_id
  secret_database_url_id       = module.secret_manager.database_url_id
  secret_razorpay_key_id_id    = module.secret_manager.razorpay_key_id_id
  secret_razorpay_secret_id    = module.secret_manager.razorpay_secret_id
  secret_razorpay_webhook_id   = module.secret_manager.razorpay_webhook_id

  api_min_instances      = var.api_min_instances
  renderer_min_instances = var.renderer_min_instances
  domain                 = var.domain

  depends_on = [
    module.iam,
    module.cloud_sql,
    module.memorystore,
    module.secret_manager,
    module.artifact_registry,
  ]
}

module "dns" {
  source     = "./modules/dns"
  project_id = var.project_id
  domain     = var.domain
  lb_ip      = module.load_balancer.ip_address

  depends_on = [google_project_service.apis, module.load_balancer]
}

module "certificate_manager" {
  source     = "./modules/certificate-manager"
  project_id = var.project_id
  domain     = var.domain
  dns_zone   = module.dns.zone_name

  depends_on = [module.dns]
}

module "load_balancer" {
  source     = "./modules/load-balancer"
  project_id = var.project_id
  region     = var.region
  domain     = var.domain

  api_cloud_run_name      = module.cloud_run.api_service_name
  renderer_cloud_run_name = module.cloud_run.renderer_service_name
  dashboard_bucket_name   = module.cloud_storage.dashboard_bucket_name

  certificate_map_id = module.certificate_manager.certificate_map_id

  depends_on = [module.cloud_run, module.cloud_storage]
}
