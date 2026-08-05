# 🚀 Deployment Guide — ProudlyPresents.in on GCP

## Prerequisites

- **GCP Account** with billing enabled
- **gcloud CLI** installed and authenticated
- **Terraform** >= 1.5 installed
- **GitHub repo** with the project code
- **Domain** `proudlypresents.in` registered (Spaceship or any registrar)

---

## Step 1: Create GCP Project & Terraform State Bucket

```bash
# Set your project ID
export PROJECT_ID="proudlypresents-prod"

# Create project (if new)
gcloud projects create $PROJECT_ID --name="ProudlyPresents Production"
gcloud config set project $PROJECT_ID

# Enable billing (required for most services)
# → Do this in the GCP Console: https://console.cloud.google.com/billing

# Create Terraform state bucket
gsutil mb -l asia-south1 gs://${PROJECT_ID}-tfstate
gsutil versioning set on gs://${PROJECT_ID}-tfstate
```

---

## Step 2: Configure Terraform

```bash
cd infra

# Create your tfvars file
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values:
# project_id = "proudlypresents-prod"
# region     = "asia-south1"
# domain     = "proudlypresents.in"
```

Update `main.tf` backend block:
```hcl
backend "gcs" {
  bucket = "proudlypresents-prod-tfstate"  # ← your bucket name
  prefix = "terraform/state"
}
```

---

## Step 3: Provision Infrastructure

```bash
cd infra

# Initialize Terraform
terraform init

# Preview changes
terraform plan -out=deploy.tfplan

# Apply (this takes ~15-20 minutes for Cloud SQL + Redis)
terraform apply deploy.tfplan
```

**Important outputs to note:**
- `load_balancer_ip` → You'll point DNS here
- `dns_nameservers` → Set these at your domain registrar
- `artifact_registry_url` → Used by CI/CD

---

## Step 4: Populate Secrets

After Terraform creates the Secret Manager containers, populate them:

```bash
# Django secret key
echo -n "$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" | \
  gcloud secrets versions add django-secret-key --data-file=-

# Database URL (use the Cloud SQL connection name from Terraform output)
echo -n "postgres://app:PASSWORD@//cloudsql/PROJECT:asia-south1:proudlypresents-db/proudlypresents" | \
  gcloud secrets versions add database-url --data-file=-

# Razorpay (use your actual keys)
echo -n "rzp_live_xxxxx" | gcloud secrets versions add razorpay-key-id --data-file=-
echo -n "your_key_secret" | gcloud secrets versions add razorpay-key-secret --data-file=-
echo -n "your_webhook_secret" | gcloud secrets versions add razorpay-webhook-secret --data-file=-

# Google OAuth
echo -n "xxxx.apps.googleusercontent.com" | gcloud secrets versions add google-oauth-client-id --data-file=-
echo -n "xxxx" | gcloud secrets versions add google-oauth-client-secret --data-file=-

# Sentry DSN (optional)
echo -n "https://xxxx@sentry.io/xxxx" | gcloud secrets versions add sentry-dsn --data-file=-
```

---

## Step 5: Set Up DNS at Registrar

Go to your domain registrar (e.g., Spaceship) and update the **nameservers** to the Google Cloud DNS nameservers output by Terraform:

```
ns-cloud-a1.googledomains.com
ns-cloud-a2.googledomains.com
ns-cloud-a3.googledomains.com
ns-cloud-a4.googledomains.com
```

> ⚠️ DNS propagation takes 24-48 hours. The wildcard SSL cert won't provision until DNS is verified.

---

## Step 6: Set Up GitHub Actions

### 6.1 Create Service Account Key

```bash
# Create JSON key for GitHub Actions
gcloud iam service-accounts keys create /tmp/github-sa-key.json \
  --iam-account pp-github-actions@${PROJECT_ID}.iam.gserviceaccount.com
```

### 6.2 Add GitHub Secrets

Go to **GitHub repo → Settings → Secrets and variables → Actions** and add:

| Secret Name | Value |
|---|---|
| `GCP_PROJECT_ID` | `proudlypresents-prod` |
| `GCP_SA_KEY` | Contents of `/tmp/github-sa-key.json` |
| `CLOUD_SQL_CONNECTION` | `proudlypresents-prod:asia-south1:proudlypresents-db` |

### 6.3 Create Branches

```bash
git checkout -b develop
git push origin develop

# Push to develop → triggers staging deploy
# Merge to main → triggers production deploy (with canary)
```

---

## Step 7: First Deploy

### Initial deployment (manual):

```bash
# 1. Build and push images manually for the first time
gcloud auth configure-docker asia-south1-docker.pkg.dev

# Build API
docker build -f backend/Dockerfile.prod -t asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/api:v1 backend/
docker push asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/api:v1

# Build Renderer
docker build --build-arg NEXT_PUBLIC_API_URL=https://api.proudlypresents.in \
  -t asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/renderer:v1 renderer/
docker push asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/renderer:v1

# 2. Run migrations
gcloud run jobs create pp-migrate \
  --region asia-south1 \
  --image asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/api:v1 \
  --command "python" \
  --args "manage.py,migrate,--noinput" \
  --set-cloudsql-instances ${PROJECT_ID}:asia-south1:proudlypresents-db \
  --vpc-connector pp-vpc-connector \
  --service-account pp-api-sa@${PROJECT_ID}.iam.gserviceaccount.com \
  --set-secrets "DJANGO_SECRET_KEY=django-secret-key:latest,DATABASE_URL=database-url:latest" \
  --set-env-vars "DJANGO_SETTINGS_MODULE=config.settings.prod" \
  --execute-now --wait

# 3. Seed data
gcloud run jobs create pp-seed \
  --region asia-south1 \
  --image asia-south1-docker.pkg.dev/${PROJECT_ID}/proudlypresents/api:v1 \
  --command "python" \
  --args "manage.py,seed_data" \
  --set-cloudsql-instances ${PROJECT_ID}:asia-south1:proudlypresents-db \
  --vpc-connector pp-vpc-connector \
  --service-account pp-api-sa@${PROJECT_ID}.iam.gserviceaccount.com \
  --set-secrets "DJANGO_SECRET_KEY=django-secret-key:latest,DATABASE_URL=database-url:latest" \
  --set-env-vars "DJANGO_SETTINGS_MODULE=config.settings.prod" \
  --execute-now --wait

# 4. Deploy dashboard SPA
cd dashboard && pnpm install && pnpm build
gsutil -m rsync -r -d dist gs://${PROJECT_ID}-dashboard-spa/
```

After this, all subsequent deploys happen automatically via GitHub Actions.

---

## CI/CD Flow

```
┌─────────────┐     ┌──────────────────────┐     ┌──────────────────────┐
│  PR to main │────▶│   CI (ci.yml)        │     │                      │
│  or develop │     │  - Lint backend      │     │                      │
└─────────────┘     │  - Test backend      │     │                      │
                    │  - Build dashboard   │     │                      │
                    │  - Build renderer    │     │                      │
                    └──────────────────────┘     │                      │
                                                 │                      │
┌─────────────┐     ┌──────────────────────┐     │                      │
│  Push to    │────▶│  deploy-staging.yml  │     │                      │
│  develop    │     │  - Build images      │     │                      │
└─────────────┘     │  - Push to AR        │     │                      │
                    │  - Run migrations    │     │                      │
                    │  - Deploy Cloud Run  │     │                      │
                    │  - Upload SPA to GCS │     │                      │
                    │  - Smoke test        │     │                      │
                    └──────────────────────┘     │                      │
                                                 │                      │
┌─────────────┐     ┌──────────────────────┐     │                      │
│  Push to    │────▶│ deploy-production.yml│     │                      │
│  main       │     │  - Build images      │     │                      │
└─────────────┘     │  - Push to AR        │     │                      │
                    │  - Run migrations    │     │                      │
                    │  - Canary deploy     │     │                      │
                    │  - Smoke test canary │     │                      │
                    │  - Promote to 100%   │     │                      │
                    │  - Upload SPA + CDN  │     │                      │
                    │  - Final smoke tests │     │                      │
                    └──────────────────────┘     │                      │
```

---

## URLs After Deployment

| Service | URL |
|---|---|
| API | `https://api.proudlypresents.in` |
| Dashboard | `https://portfolio.proudlypresents.in` |
| Portfolio (wildcard) | `https://{subdomain}.proudlypresents.in` |
| Health Check | `https://api.proudlypresents.in/healthz/` |

---

## Estimated GCP Costs (Monthly)

| Service | Tier | Est. Cost |
|---|---|---|
| Cloud Run (API) | 1 min instance | ~₹1,500 |
| Cloud Run (Worker) | 1 min instance | ~₹1,500 |
| Cloud Run (Renderer) | 0 min, scale-to-zero | ~₹500 |
| Cloud SQL | db-f1-micro | Free tier / ~₹700 |
| Memorystore Redis | 1GB Basic | ~₹2,000 |
| Cloud Storage | Dashboard + Assets | ~₹100 |
| Load Balancer | Global HTTPS | ~₹1,500 |
| DNS + Certs | Cloud DNS + Cert Manager | ~₹100 |
| **Total** | | **~₹7,900/mo (~$95)** |

> Costs scale down if using `min_instances=0` on API (cold starts ~2-5s).
