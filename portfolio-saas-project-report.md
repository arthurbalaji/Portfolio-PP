# AI Portfolio Builder Platform — Production Project Report

**Domain:** proudlypresents.in (registrar: Spaceship)
**Stack:** React (SPA) + Next.js (renderer) · Django + DRF · PostgreSQL · Celery + Redis · Vertex AI (Gemini) · GCP

---

## 1. Executive Summary

A multi-tenant SaaS platform where a user signs up, describes their preferences (role, industry, style, content), and an AI agent (Gemini via Vertex AI) generates a complete portfolio website. The platform:

- Lets each user create **multiple portfolios**, each auto-published to a **unique subdomain** of `proudlypresents.in` (e.g. `riya-dev.proudlypresents.in`), with **subdomain-availability checking**.
- Lets each portfolio embed **forms** (contact, hire-me, newsletter, custom), whose **submissions are stored and viewable** in a dashboard.
- Sells **3 subscription plans** differentiated by traffic allowance, custom-domain support, and included **AI tokens** (tokens = currency for AI create/update actions).
- Allows **buying extra tokens** and **extra portfolio slots** as add-ons, independent of the base plan.
- Runs entirely on **GCP**, containerized, autoscaled, CI/CD-driven.

---

## 2. Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Builder/Dashboard frontend | React 18 + Vite, TypeScript, TanStack Query, Zustand, Tailwind + shadcn/ui | The app the user logs into to create/manage portfolios |
| Portfolio component library | shadcn/ui, MagicUI, Aceternity UI, ReactBits | Pre-built, curated section components the AI composes portfolios from (see §7.3) |
| Portfolio renderer frontend | Next.js 14 (App Router, SSR/ISR) | Renders the *published* portfolio sites for SEO + speed |
| Backend API | Django 5 + Django REST Framework | Multi-tenant API, auth, billing, forms |
| Async workers | Celery + Redis (broker) | AI generation jobs, DNS/SSL checks, emails, usage rollups |
| DB | PostgreSQL 15 (Cloud SQL) | Row-level multi-tenancy via `owner_id` + `portfolio_id` FKs |
| Object storage | Google Cloud Storage | Portfolio images, resumes, generated assets, static/media |
| Cache/broker | Memorystore for Redis | Celery broker, rate limiting, hot-portfolio cache |
| AI | Vertex AI — Gemini (via Vertex AI Agent/Model Garden) | Content generation, structured JSON output, image prompts |
| Search (optional, phase 2) | Postgres full text / Vertex AI Search | Template & portfolio content search |
| Payments | Razorpay (INR only) | Plans (via Razorpay Subscriptions), token top-ups & extra-portfolio purchases (via Razorpay Orders/Checkout) |
| DNS / domain | Spaceship (registrar) → Google Cloud DNS (managed zone) | Wildcard `*.proudlypresents.in`, custom domain CNAME/TXT verification |
| Infra | GCP: Cloud Run, Cloud SQL, Cloud Load Balancing, Cloud CDN, Certificate Manager, Cloud Tasks, Pub/Sub, Secret Manager, Artifact Registry, Cloud Build | Serverless-first, autoscaling |
| Observability | Cloud Logging, Cloud Monitoring, Sentry | Errors, latency, uptime, AI-cost tracking |

---

## 3. High-Level Architecture

```mermaid
flowchart TB
    subgraph Client
        A[Dashboard SPA<br/>portfolio.proudlypresents.in]
        B[Visitor Browser<br/>*.proudlypresents.in / custom domain]
    end

    subgraph Edge["GCP Edge"]
        LB[Global HTTPS Load Balancer<br/>+ Cloud CDN + Certificate Manager<br/>(wildcard + custom domain certs)]
    end

    subgraph Render["Cloud Run: Portfolio Renderer (Next.js)"]
        R1[SSR/ISR pages<br/>resolves tenant by Host header]
    end

    subgraph API["Cloud Run: Django API (DRF)"]
        API1[Auth / Users]
        API2[Portfolios / Templates]
        API3[Forms / Submissions]
        API4[Billing / Tokens / Plans]
        API5[Domains / Subdomain availability]
        API6[AI Generation orchestration]
    end

    subgraph Async["Cloud Run Worker: Celery"]
        W1[AI generation tasks]
        W2[Domain verification + SSL provisioning]
        W3[Usage/traffic rollups, emails, webhooks]
    end

    subgraph Data
        PG[(Cloud SQL - PostgreSQL)]
        RD[(Memorystore Redis)]
        GCS[(Cloud Storage - media/assets)]
    end

    subgraph External
        VX[Vertex AI - Gemini]
        PAY[Razorpay]
        DNS[Cloud DNS + Spaceship registrar]
    end

    A --> LB --> API
    B --> LB --> R1
    R1 -->|internal API, cached| API2
    API --> PG
    API --> RD
    API --> GCS
    API6 --> W1
    W1 --> VX
    API4 --> PAY
    API5 --> W2 --> DNS
    W3 --> RD
    API --> RD
```

**Routing logic:** one wildcard DNS record (`*.proudlypresents.in`) points at the Load Balancer. The Next.js renderer reads the `Host` header on every request, strips the domain to get the tenant key (subdomain or custom domain), looks up the matching `Portfolio` via a cached internal API call, and server-renders it. This avoids creating a DNS record per portfolio — only **one** wildcard record is needed. Custom domains (paid feature) are the only case that needs per-domain verification + a Google-managed SSL certificate.

---

## 4. Multi-Tenancy Model

- **Tenant unit = Portfolio**, not User. A `User` owns N `Portfolio` rows (N bounded by plan + purchased add-ons).
- All content, forms, submissions, and assets are scoped by `portfolio_id`; DRF permission classes enforce `request.user == portfolio.owner` (or collaborator, phase 2) on every query.
- Subdomain resolution is a single indexed lookup: `Portfolio.objects.select_related('domain').get(domain__subdomain=key)` with Redis caching (TTL 60s, invalidated on publish/update).

---

## 5. Database Schema (PostgreSQL)

### 5.1 Accounts & Billing

```
User (Django custom user, AUTH_USER_MODEL)
 - id (uuid, pk)
 - email (unique)
 - full_name
 - phone (nullable)
 - is_email_verified (bool)
 - auth_provider (enum: email, google)
 - created_at, updated_at

Plan
 - id (pk)
 - code (enum: STARTER, GROWTH, PRO)
 - name
 - price_monthly, price_yearly (decimal, INR)
 - max_portfolios (int)
 - included_tokens_monthly (int)
 - monthly_traffic_limit (int, page views)
 - allows_custom_domain (bool)
 - allows_form_export (bool)
 - priority_support (bool)
 - is_active (bool)

Subscription
 - id (pk)
 - user_id (fk -> User)
 - plan_id (fk -> Plan)
 - status (enum: trialing, active, past_due, canceled)
 - billing_cycle (monthly/yearly)
 - current_period_start, current_period_end
 - cancel_at_period_end (bool)
 - gateway_customer_id, gateway_subscription_id
 - created_at, updated_at

TokenWallet
 - id (pk)
 - user_id (fk -> User, one-to-one)
 - balance (int)          -- current usable AI tokens
 - lifetime_purchased (int)
 - lifetime_consumed (int)
 - updated_at

TokenTransaction
 - id (pk)
 - wallet_id (fk -> TokenWallet)
 - type (enum: monthly_grant, purchase, consume, refund, bonus)
 - amount (int, signed)
 - balance_after (int)
 - reference_type (enum: ai_job, order, admin) 
 - reference_id (uuid, nullable)
 - created_at

PortfolioSlotPurchase
 - id (pk)
 - user_id (fk -> User)
 - quantity (int)          -- extra portfolio slots bought
 - order_id (fk -> Order)
 - created_at

Order
 - id (pk)
 - user_id (fk -> User)
 - order_type (enum: plan_subscription, token_topup, extra_slots)
 - amount (decimal, INR)
 - razorpay_order_id
 - razorpay_payment_id (nullable until captured)
 - razorpay_signature (stored for audit after verification)
 - status (enum: created, paid, failed, refunded)
 - metadata (jsonb)         -- e.g. {"tokens": 500} or {"slots": 2}
 - created_at

RazorpaySubscription   -- only used for recurring Plan billing
 - id (pk)
 - subscription_id (fk -> Subscription, one-to-one)
 - razorpay_subscription_id
 - razorpay_plan_id           -- Razorpay-side plan (mirrors our Plan.code + billing_cycle)
 - status (enum: created, authenticated, active, paused, halted, cancelled, completed)
 - short_url                  -- Razorpay-hosted auth link, used during checkout
 - updated_at
```

### 5.2 Portfolios & Content

```
Portfolio
 - id (uuid, pk)
 - owner_id (fk -> User)
 - name (internal label)
 - status (enum: draft, generating, published, suspended, archived)
 - template_id (fk -> Template)
 - theme_config (jsonb)        -- colors, fonts, layout toggles
 - content (jsonb)             -- per section: {variant, props} pairs, e.g. hero.variant="aceternity-spotlight" (see §7.3 component registry)
 - seo (jsonb)                 -- title, description, og_image
 - published_at (nullable)
 - created_at, updated_at

PortfolioVersion
 - id (pk)
 - portfolio_id (fk -> Portfolio)
 - version_number (int)
 - content_snapshot (jsonb)
 - created_by (enum: user, ai)
 - created_at

Template
 - id (pk)
 - name, slug
 - category (enum: developer, designer, photographer, writer, business, generic)
 - preview_image_url
 - base_structure (jsonb)      -- per section: allowed_variants[] (shadcn/Aceternity/MagicUI/ReactBits-derived) + prop_schema (see §7.3)
 - is_active (bool)

Domain
 - id (pk)
 - portfolio_id (fk -> Portfolio, one-to-one)
 - subdomain (varchar, unique, indexed)     -- e.g. "riya-dev"
 - custom_domain (varchar, unique, nullable) -- e.g. "riya.dev"
 - custom_domain_status (enum: none, pending_dns, verified, ssl_issued, failed)
 - dns_verification_token (varchar, nullable)
 - ssl_cert_ref (varchar, nullable)         -- Certificate Manager resource name
 - created_at, updated_at

Asset
 - id (pk)
 - portfolio_id (fk -> Portfolio)
 - file_url (GCS path)
 - kind (enum: image, resume_pdf, favicon, generated_image)
 - created_at

AIGenerationJob
 - id (uuid, pk)
 - portfolio_id (fk -> Portfolio)
 - user_id (fk -> User)
 - job_type (enum: create, update_section, regenerate_theme, full_regenerate)
 - input_preferences (jsonb)   -- form answers / free-text prompt
 - status (enum: queued, running, succeeded, failed)
 - model_used (varchar)        -- e.g. "gemini-2.5-pro"
 - tokens_charged (int)
 - error_message (text, nullable)
 - started_at, completed_at
 - created_at
```

### 5.3 Forms & Submissions

```
Form
 - id (uuid, pk)
 - portfolio_id (fk -> Portfolio)
 - name
 - purpose (enum: contact, hire_me, newsletter, custom)
 - fields_schema (jsonb)       -- [{key, label, type, required, options?}]
 - notify_email (bool, default true)
 - is_active (bool)
 - created_at, updated_at

FormSubmission
 - id (uuid, pk)
 - form_id (fk -> Form)
 - portfolio_id (fk -> Portfolio, denormalized for fast filtering)
 - data (jsonb)                -- {field_key: value}
 - ip_address, user_agent
 - is_spam (bool, default false)  -- reCAPTCHA/Cloud Armor flag
 - created_at
```

### 5.4 Traffic / Usage

```
PageViewEvent (or aggregated table, ingested async)
 - id (bigint, pk)
 - portfolio_id (fk -> Portfolio)
 - path
 - referrer
 - country
 - created_at (indexed, partitioned monthly)

UsageMonthlyRollup
 - id (pk)
 - portfolio_id (fk -> Portfolio)
 - year_month (varchar, "2026-08")
 - page_views (int)
 - unique_visitors (int)
```

Indexes: `Domain.subdomain` (unique btree), `Domain.custom_domain` (unique btree, partial where not null), `FormSubmission(form_id, created_at desc)`, `PageViewEvent(portfolio_id, created_at)`.

---

## 6. Backend Structure (Django Apps)

```
backend/
├── config/                    # settings (base/staging/prod), asgi, celery.py
├── apps/
│   ├── accounts/              # User model, auth (JWT/session), Google OAuth
│   ├── billing/                # Plan, Subscription, TokenWallet, Order, gateway webhooks
│   ├── portfolios/             # Portfolio, PortfolioVersion, Template, Asset
│   ├── domains/                 # Domain, subdomain availability, custom domain verification
│   ├── forms_engine/            # Form, FormSubmission, spam filtering, CSV export
│   ├── ai_studio/                # AIGenerationJob, Vertex AI client, prompt templates
│   ├── analytics/                 # PageViewEvent ingestion, rollups
│   └── common/                     # permissions, pagination, throttling, mixins
├── celery_app.py
└── manage.py
```

### 6.1 Key backend responsibilities

**accounts**
- Custom `User` model, email+password auth issuing JWT (access + refresh via `SimpleJWT`), Google OAuth login.
- On signup: create `TokenWallet` (0 balance), auto-assign free `STARTER` trial subscription (optional 7–14 day trial policy).

**billing (Razorpay only)**
- **Plans (recurring):** `POST /api/billing/checkout/plan/` → backend creates/fetches a matching **Razorpay Plan** (`razorpay_plan_id`, mapped 1:1 to our `Plan.code` + `billing_cycle`), then creates a **Razorpay Subscription** (`razorpay.subscription.create`) and returns its `short_url` / `subscription_id` to the frontend, which opens **Razorpay Checkout** in subscription mode.
- **One-time purchases (tokens, extra slots):** `POST /api/billing/checkout/tokens/` and `POST /api/billing/checkout/slots/` → backend creates a **Razorpay Order** (`razorpay.order.create`, amount in paise, currency `INR`), returns `order_id` + `key_id` to the frontend for standard Checkout.
- **Frontend confirmation:** on successful Checkout, Razorpay returns `razorpay_payment_id`, `razorpay_order_id` (or `razorpay_subscription_id`), and `razorpay_signature` to the frontend, which posts them to `POST /api/billing/verify/` — backend re-verifies the HMAC signature server-side (never trusts the client-reported success alone) before crediting anything.
- **Webhooks** (`POST /api/billing/webhooks/razorpay/`, verified via `X-Razorpay-Signature` + webhook secret from Secret Manager) are the source of truth and handle the async/edge cases (delayed capture, subscription charge success/failure, disputes):
  - `order.paid` (token/slot orders) → `TokenWallet.balance += amount` (log `TokenTransaction(type=purchase)`) or increment `extra_portfolio_slots`, idempotent on `razorpay_payment_id`.
  - `subscription.activated` / `subscription.charged` → upsert `Subscription(status=active)`, grant `included_tokens_monthly` to wallet, extend `current_period_end`.
  - `subscription.pending` / `subscription.halted` → mark `Subscription.status=past_due`, trigger dunning email; after grace period, downgrade to Starter or suspend publishing.
  - `subscription.cancelled` → mark `cancel_at_period_end` handling, revert to Starter at period end.
  - `refund.processed` → mark `Order.status=refunded`, reverse tokens/slots if applicable.
- Monthly Celery beat task (backstop, in case a webhook is missed): reconciles `Subscription` state against Razorpay's API for any subscription not updated in >36h, and resets `monthly_traffic_limit` usage counters at the start of each billing period.
- All amounts stored/charged in **INR only**; Razorpay Checkout is configured with `currency: "INR"` and UPI/cards/netbanking/wallets enabled per Razorpay's standard method set.

**portfolios**
- CRUD for `Portfolio`; enforces `count(user.portfolios) <= plan.max_portfolios + extra_portfolio_slots` before creation.
- `PATCH /api/portfolios/{id}/content/` — manual (non-AI) content edits, auto-saves a `PortfolioVersion`.
- `POST /api/portfolios/{id}/publish/` — flips status to `published`, sets `published_at`, invalidates renderer cache for that subdomain.
- `POST /api/portfolios/{id}/rollback/{version_id}/` — restores a prior version.

**domains**
- `GET /api/domains/check/?subdomain=riya-dev` — user-preferred name (`userpreferedname.proudlypresents.in`) availability check (regex validate: lowercase, 3–30 chars, alphanumeric+hyphen, not in reserved list `www, api, portfolio, admin, mail, ns1, ns2, billing, status...`), queries `Domain` table for uniqueness, returns suggestions if taken (`riya-dev-2`, `riya-dev-portfolio`, etc.).
- `POST /api/domains/claim/` — atomically reserves subdomain for a portfolio (DB unique constraint is the real guard; API does optimistic check + `IntegrityError` fallback).
- `POST /api/domains/custom/` — accepts a custom domain (paid plans only), generates a `dns_verification_token`, returns required DNS records (`TXT _proudpresents-verify.<domain>` and `CNAME <domain> -> cname.proudlypresents.in`) for the user to add at their registrar.
- Celery task `verify_custom_domain` polls DNS (via `dnspython`) every few minutes until verified, then calls **Certificate Manager API** to provision a managed SSL cert mapped to that hostname, then flips status to `ssl_issued`.

**forms_engine**
- `Form` CRUD scoped to a portfolio (created by the AI generator or manually by the user — e.g. "add a contact form").
- Public submission endpoint (no auth, rate-limited, CSRF-exempt but protected by hidden honeypot field + optional reCAPTCHA v3 + Cloud Armor): `POST /api/public/forms/{form_id}/submit/`.
- `GET /api/portfolios/{id}/forms/{form_id}/submissions/` — paginated, filterable, owner-only.
- `GET /api/portfolios/{id}/forms/{form_id}/submissions/export/` — CSV export (plan-gated: `allows_form_export`).
- On submission: Celery task emails the portfolio owner a notification (if `notify_email=true`).

**ai_studio**
- Central orchestration for Gemini calls via the **Vertex AI SDK**.
- `POST /api/portfolios/{id}/ai/generate/` — body: `{preferences: {...}, mode: "create"|"update_section"|"regenerate_theme"}`.
  1. Checks `TokenWallet.balance >= cost_for(job_type)` (cost table below) — 402-style error if insufficient, with a "buy tokens" CTA.
  2. Creates `AIGenerationJob(status=queued)`, enqueues Celery task, returns `job_id` immediately (frontend polls or uses WebSocket/SSE for progress).
  3. Celery task builds a structured prompt (system instructions + user preferences + current `content` if updating), calls Gemini with a **JSON schema-constrained response** (Vertex AI structured output) so the model returns a validated portfolio-content object matching `base_structure`.
  4. On success: saves new `PortfolioVersion`, updates `Portfolio.content`, deducts tokens (`TokenTransaction(type=consume)`), marks job `succeeded`.
  5. On failure: refunds tokens, marks job `failed` with `error_message`.
- Optional: Gemini can also propose form field schemas ("add a hire-me form with budget and timeline fields") which get created as `Form` rows.

**Token cost table (example, configurable in settings/DB):**

| Action | Token cost |
|---|---|
| Full portfolio generation (create) | 20 |
| Regenerate one section (about/projects/skills) | 5 |
| Theme/style regeneration | 8 |
| Full regenerate (existing portfolio) | 15 |

**analytics**
- Lightweight `POST /api/public/collect/` beacon called by the renderer (or a small inline script) — writes to `PageViewEvent` via a Pub/Sub topic → Cloud Run subscriber → batched insert (avoids hammering Postgres on every page view).
- Nightly Celery task rolls up into `UsageMonthlyRollup`; enforces `monthly_traffic_limit` by suspending or rate-limiting delivery (soft: shows "traffic limit reached, upgrade" page) once exceeded.

### 6.2 Core REST API surface (representative, not exhaustive)

```
Auth
POST   /api/auth/signup/
POST   /api/auth/login/
POST   /api/auth/token/refresh/
POST   /api/auth/google/
POST   /api/auth/password/reset/

Portfolios
GET    /api/portfolios/
POST   /api/portfolios/
GET    /api/portfolios/{id}/
PATCH  /api/portfolios/{id}/
DELETE /api/portfolios/{id}/
POST   /api/portfolios/{id}/publish/
POST   /api/portfolios/{id}/unpublish/
GET    /api/portfolios/{id}/versions/
POST   /api/portfolios/{id}/versions/{version_id}/rollback/

AI Studio
POST   /api/portfolios/{id}/ai/generate/
GET    /api/ai/jobs/{job_id}/           # poll status
GET    /api/ai/jobs/{job_id}/stream/    # SSE progress (optional)

Domains
GET    /api/domains/check/?subdomain=
POST   /api/domains/claim/
POST   /api/domains/custom/
GET    /api/domains/custom/{id}/status/
DELETE /api/domains/custom/{id}/

Forms
GET    /api/portfolios/{id}/forms/
POST   /api/portfolios/{id}/forms/
PATCH  /api/portfolios/{id}/forms/{form_id}/
DELETE /api/portfolios/{id}/forms/{form_id}/
GET    /api/portfolios/{id}/forms/{form_id}/submissions/
GET    /api/portfolios/{id}/forms/{form_id}/submissions/export/
POST   /api/public/forms/{form_id}/submit/     # unauthenticated, public site

Billing
GET    /api/billing/plans/
GET    /api/billing/subscription/
POST   /api/billing/checkout/plan/          # returns Razorpay subscription_id + short_url
POST   /api/billing/checkout/tokens/        # returns Razorpay order_id
POST   /api/billing/checkout/slots/         # returns Razorpay order_id
POST   /api/billing/verify/                 # frontend posts razorpay_payment_id/order_id/signature for server-side verification
POST   /api/billing/webhooks/razorpay/      # source of truth, HMAC-verified
POST   /api/billing/subscription/cancel/    # cancel_at_period_end = true
GET    /api/billing/wallet/
GET    /api/billing/transactions/
GET    /api/billing/invoices/               # Razorpay-generated invoice links

Public (Renderer-facing)
GET    /api/public/portfolios/by-host/?host=riya-dev.proudlypresents.in
POST   /api/public/collect/
```

---

## 7. Frontend Structure

### 7.1 Dashboard SPA (React + Vite) — `portfolio.proudlypresents.in`

```
src/
├── app/                    # router, providers (QueryClient, Auth, Theme)
├── pages/
│   ├── auth/
│   │   ├── LoginPage.tsx
│   │   ├── SignupPage.tsx
│   │   └── ForgotPasswordPage.tsx
│   ├── onboarding/
│   │   └── OnboardingWizard.tsx        # first-time: pick niche, style, sample content
│   ├── dashboard/
│   │   └── DashboardHome.tsx           # portfolio cards, quick stats, token balance
│   ├── portfolio/
│   │   ├── PortfolioListPage.tsx
│   │   ├── PortfolioCreatePage.tsx     # AI prompt/preferences form -> triggers generation
│   │   ├── PortfolioBuilderPage.tsx    # section editor + live preview iframe
│   │   ├── PortfolioThemePage.tsx      # colors/fonts/layout
│   │   ├── PortfolioSEOPage.tsx
│   │   ├── PortfolioDomainPage.tsx     # subdomain availability check UI, custom domain setup
│   │   ├── PortfolioVersionsPage.tsx   # history + rollback
│   │   └── PortfolioPublishModal.tsx
│   ├── forms/
│   │   ├── FormsListPage.tsx           # per portfolio
│   │   ├── FormBuilderPage.tsx         # drag/drop fields (or AI-suggested)
│   │   └── FormSubmissionsPage.tsx     # table + filters + CSV export button
│   ├── analytics/
│   │   └── PortfolioAnalyticsPage.tsx  # traffic vs plan limit
│   ├── billing/
│   │   ├── PlansPage.tsx               # 3-tier pricing table + upgrade/downgrade
│   │   ├── TokensPage.tsx              # balance, buy-token bundles, transaction history
│   │   ├── ExtraSlotsPage.tsx          # buy additional portfolio slots
│   │   └── InvoicesPage.tsx
│   └── settings/
│       ├── ProfilePage.tsx
│       └── AccountSecurityPage.tsx
├── components/              # shared UI: TokenBadge, PlanBadge, SubdomainInput, FormFieldEditor...
├── features/                # feature-scoped hooks/api (portfolios, forms, billing, ai)
├── lib/                     # api client (axios/fetch + interceptors for JWT refresh)
└── stores/                  # zustand: auth store, active-portfolio store
```

Notable UX flows:

- **Create portfolio wizard:** niche/role → tone (professional/creative/minimal) → sections wanted → upload resume/LinkedIn (optional, parsed) → **live subdomain availability field** (debounced `GET /api/domains/check`) → submit → shows AI-generation progress (polling `AIGenerationJob`) → redirects to builder with generated draft.
- **Builder page:** section-by-section cards (Hero, About, Projects, Skills, Experience, Contact) each with an "Edit manually" and a "Regenerate with AI" button (shows token cost before confirming); live preview pane renders the same React components the public renderer uses (shared component library) via a preview iframe pointed at a draft-preview API.
- **Token balance** always visible in the topbar; low-balance triggers an inline upsell.

### 7.2 Portfolio Renderer (Next.js) — `*.proudlypresents.in`

```
renderer/
├── app/
│   ├── layout.tsx                 # resolves tenant from headers()
│   ├── page.tsx                    # portfolio home (sections from content JSON)
│   ├── [slug]/page.tsx             # optional multi-page portfolios (e.g. /projects/[id])
│   ├── not-found.tsx               # unclaimed/suspended subdomain
│   └── api/collect/route.ts        # lightweight analytics beacon proxy
├── components/sections/            # Hero, About, ProjectsGrid, SkillsList, ExperienceTimeline, ContactForm...
├── lib/tenant.ts                    # host header -> portfolio fetch (with Redis-backed edge cache)
└── middleware.ts                    # blocks reserved/unpublished hosts, injects CSP headers
```

- ISR (`revalidate: 60`) per portfolio path, with on-demand revalidation triggered by the backend on `publish`.
- `ContactForm` (and other form types) render from `Form.fields_schema` and POST to `/api/public/forms/{id}/submit/` on the Django API directly (CORS-restricted to `*.proudlypresents.in` and any verified custom domains).
- Custom domain requests are matched the same way (Host header = full custom domain, `Domain.custom_domain` lookup).

### 7.3 UI Component System — shadcn/ui + MagicUI + Aceternity UI + ReactBits

**Critical design decision:** the AI never generates raw JSX/CSS. It only ever generates **content JSON + a chosen component "variant" per section**, which the renderer maps to a pre-built React component. This keeps output secure (no arbitrary code execution risk), consistent (every portfolio stays on-brand and performant), and reviewable (each variant is hand-QA'd once, then reused across thousands of portfolios). The four libraries cover distinct roles rather than overlapping:

| Library | Role in the system | Used for |
|---|---|---|
| **shadcn/ui** | Structural/functional primitives | Buttons, form inputs, dialogs, cards, tabs, navigation menu, toasts — the "boring but reliable" building blocks used both in the Dashboard SPA and inside every portfolio (e.g. `ContactForm` fields, nav bar, project-detail dialog) |
| **Aceternity UI** | High-impact visual/animated sections | Hero backgrounds (spotlight, aurora, beams), 3D tilt project cards, "text generate" reveal effects, sticky-scroll feature sections — mainly Hero and Projects sections |
| **MagicUI** | Marketing-style motion components | Animated bento grids (skills/services), marquee (logos/tech stack), animated avatars/orbiting icons, number counters (experience stats), animated gradient/border wrappers — mainly About, Skills, and Experience/Stats sections |
| **ReactBits** | Micro text/scroll animations | Split-text and typewriter headlines, gradient/shiny text, scroll-reveal wrappers, cursor/hover flair — layered on top of the above for polish across all sections |

**How this is implemented:**

1. **Component registry.** All four libraries are vendored as source (the standard install pattern for MagicUI/Aceternity/shadcn is a CLI that copies component code into the repo, not an npm runtime dependency; ReactBits components are similarly copy-pasted in). They live in `renderer/components/ui/` (shadcn primitives) and `renderer/components/blocks/` (Aceternity/MagicUI/ReactBits-derived section blocks), each wrapped into a typed component with a narrow, documented prop interface — e.g. `<HeroSpotlight headline subtext primaryCta secondaryCta backgroundVariant />`.
2. **Variant catalog table** (extends the `Template` model, §5.2): each `Template.base_structure` enumerates, per section, the allowed component variants and their prop schema, e.g.:
   ```json
   {
     "hero": {
       "allowed_variants": ["aceternity-spotlight", "aceternity-aurora", "magicui-animated-gradient"],
       "prop_schema": {"headline": "string", "subtext": "string", "primaryCta": "cta_object", "backgroundVariant": "enum:blue|violet|slate"}
     },
     "skills": {
       "allowed_variants": ["magicui-bento-grid", "magicui-marquee", "reactbits-orbit"],
       "prop_schema": { "...": "..." }
     }
   }
   ```
3. **AI's job** narrows to: pick one `allowed_variant` per section (matching the user's stated tone — e.g. "minimal" biases toward shadcn-only/no heavy motion, "creative/bold" biases toward Aceternity/MagicUI-heavy variants) + populate that variant's `prop_schema` with real content. This is enforced by the Gemini structured-output JSON schema described in §8, so the model literally cannot emit a variant or prop key that doesn't exist in the registry.
4. **Rendering:** `components/sections/*` (e.g. `Hero.tsx`) is a thin switch that reads `content.hero.variant` and renders the matching block from `components/blocks/`, passing `content.hero.props`. Unknown/invalid variants fall back to a safe default (a shadcn-only, animation-free layout) so a malformed AI response never breaks a live site.
5. **Performance:** Aceternity/MagicUI motion components (Framer Motion-based) are dynamically imported (`next/dynamic`, `ssr: false` where the effect is purely decorative) and code-split per variant, so a portfolio using only 2 of the 12 available hero variants doesn't ship the JS for the other 10.
6. **Dashboard reuse:** the Dashboard SPA's builder preview pane imports the exact same `components/blocks/` package (published as an internal workspace package, e.g. via a monorepo with pnpm workspaces) so the live preview during editing is pixel-identical to the published renderer output — no drift between "what you see in the builder" and "what visitors see."

---

## 8. AI Generation Pipeline (detail)

1. User submits preferences (niche, tone, sections, optional resume text/LinkedIn URL, sample links).
2. Django validates token balance, creates `AIGenerationJob`, publishes to Celery.
3. Celery worker constructs a prompt: system instructions (the site's structured JSON schema, writing-style rules, section constraints, **the component variant registry for the chosen `Template`** — i.e. which shadcn/Aceternity/MagicUI/ReactBits-derived variants exist per section and their prop schemas) + user preferences + (if updating) current content diffed against last version.
4. Calls **Vertex AI Gemini** with `response_mime_type: application/json` and a **JSON schema constrained to the variant registry** so the model must return a validated object per section as `{variant: "<one of allowed_variants>", props: {...matching prop_schema}}`, e.g. `{hero: {variant, props}, about: {variant, props}, projects: {variant, props: {items: [...]}}, skills: {variant, props}, experience: {variant, props}, contact: {variant, props}, suggested_forms: [...]}`. This guarantees the model can only select components that actually exist and only populate props that component actually accepts.
5. Backend runs schema validation (`pydantic`/`jsonschema`) against both content types **and** the variant registry; on failure, retries once with a corrective follow-up prompt; on repeated failure, job fails, tokens are refunded, and the renderer's safe-default (shadcn-only) variant is used so the portfolio is never left broken.
6. On success: content saved as a new `PortfolioVersion`, `Portfolio.content` updated, any `suggested_forms` created as draft `Form` rows for user approval, tokens deducted, job marked `succeeded`.
7. Frontend polls `/api/ai/jobs/{id}/` (or SSE) and then reloads the builder/preview.

**Cost governance:** Vertex AI usage is logged per job (`model_used`, token counts from the API response) into a `AIGenerationJob` metadata field for internal cost monitoring — decoupled from the *product* token economy (which is a business-defined credit system, not 1:1 with Gemini's own token usage).

---

## 9. Subscription Plans (example structure — tune pricing to market)

| | **Starter** | **Growth** | **Pro** |
|---|---|---|---|
| Portfolios included | 1 | 3 | 10 |
| AI tokens / month | 30 | 120 | 400 |
| Monthly traffic limit | 5,000 views | 50,000 views | Unlimited (fair-use) |
| Subdomain (`*.proudlypresents.in`) | ✅ | ✅ | ✅ |
| Custom domain | ❌ | 1 domain | Unlimited domains |
| Form submission storage | ✅ (last 100/form) | ✅ (unlimited) | ✅ (unlimited) |
| CSV export of submissions | ❌ | ✅ | ✅ |
| Priority AI generation queue | ❌ | ❌ | ✅ |
| Priority support | ❌ | ❌ | ✅ |

**Add-ons (any plan):**
- Token bundles: e.g. 100 / 500 / 2,000 tokens, one-time purchase, never expire (or expire in 12 months — policy choice).
- Extra portfolio slots: purchased in units of 1, stacks on top of `plan.max_portfolios` (`extra_portfolio_slots` field on `User` or a dedicated `PortfolioSlotPurchase` ledger).

Traffic overage handling: soft-block with an "upgrade to continue" interstitial on the renderer once `UsageMonthlyRollup.page_views` exceeds the plan limit for the period (checked at the edge via a cached counter in Redis, not a per-request DB hit).

---

## 10. GCP Infrastructure & Deployment

### 10.1 Services map

| Concern | GCP Service |
|---|---|
| Django API + Celery workers | Cloud Run (2 services: `api`, `worker`) — autoscaling, min instances >0 for `api` to avoid cold starts |
| Next.js renderer | Cloud Run (`renderer` service) or Firebase Hosting w/ Cloud Run backend |
| Dashboard SPA (static) | Cloud Storage bucket + Cloud CDN, or Firebase Hosting |
| Database | Cloud SQL for PostgreSQL (HA config, automated backups, PITR) |
| Cache/broker | Memorystore for Redis |
| Async task scheduling (webhooks, beat) | Cloud Scheduler → triggers Celery beat tasks / Cloud Tasks |
| Media/assets | Cloud Storage (`portfolio-assets` bucket), signed URLs for private uploads (e.g. resumes) |
| DNS | Cloud DNS managed zone for `proudlypresents.in` (NS delegated from Spaceship registrar) |
| SSL | Certificate Manager — one wildcard cert for `*.proudlypresents.in`, per-hostname managed certs for custom domains |
| Load balancing | Global external HTTPS Load Balancer, URL map routing by Host header to `renderer` vs `api` vs dashboard bucket |
| Secrets | Secret Manager (DB creds, Vertex AI SA key, Razorpay key_id/key_secret + webhook secret) |
| CI/CD | Cloud Build triggers on GitHub push → build container → push to Artifact Registry → deploy to Cloud Run |
| Monitoring | Cloud Monitoring + Logging, uptime checks per subdomain sample, Sentry for app errors |
| Security | Cloud Armor (WAF/rate limiting on public form-submit + collect endpoints), IAM least-privilege service accounts per Cloud Run service |

### 10.2 Domain/DNS flow (Spaceship → GCP)

1. Domain `proudlypresents.in` remains registered at Spaceship.
2. Create a **Cloud DNS managed zone** for `proudlypresents.in`; update **nameservers at Spaceship** to point to Google Cloud DNS's assigned NS records (one-time setup).
3. In Cloud DNS, add:
   - `A`/`ALIAS` record for `proudlypresents.in` and `www` → Load Balancer IP (marketing/landing page).
   - `A` record for `portfolio.proudlypresents.in` → Load Balancer IP (dashboard SPA).
   - **Wildcard** `A` record `*.proudlypresents.in` → Load Balancer IP (all portfolio subdomains, resolved at the application layer).
4. Certificate Manager: one wildcard managed certificate for `*.proudlypresents.in` (Google supports wildcard certs when domain is managed via Cloud DNS with DNS authorization) + `proudlypresents.in`/`portfolio.proudlypresents.in`.
5. Custom domains (user-owned, e.g. `riya.dev`): user adds a `CNAME` at *their* registrar pointing to `cname.proudlypresents.in` (or directly to the LB's IP with an `A` record, plus a `TXT` ownership-verification record). Backend polls until verified, then Certificate Manager provisions a per-hostname managed cert and the LB's URL map is updated (via Terraform/API) to include the new host → renderer routing rule.

### 10.3 CI/CD pipeline

```
GitHub (main branch) 
  → Cloud Build trigger
     → run tests (pytest for Django, vitest/jest for React, playwright for e2e)
     → build Docker images (api, worker, renderer) 
     → push to Artifact Registry
     → run Django migrations (Cloud Build step invoking `python manage.py migrate` against Cloud SQL via Cloud SQL Auth Proxy)
     → deploy to Cloud Run (staged: staging revision → smoke test → promote to 100% traffic)
  → Dashboard SPA build → deploy to Cloud Storage bucket + CDN cache invalidation
```

Environments: `dev` (local docker-compose), `staging` (GCP project #2), `production` (GCP project #1) — fully separate GCP projects for isolation and IAM boundaries.

---

## 11. Security & Compliance

- JWT access (short-lived, 15 min) + refresh tokens (httpOnly cookie), rotation on use.
- Per-portfolio ownership checks on every mutating endpoint (DRF `IsOwner` permission class).
- Public form-submit and analytics-collect endpoints: rate-limited per IP via Cloud Armor + DRF throttling, honeypot field, optional reCAPTCHA v3 score threshold.
- Content Security Policy on renderer to prevent injected script content from AI-generated text (all rendered text is escaped; only whitelisted rich-text tags allowed via a sanitizer).
- Signed, expiring URLs for private asset downloads (resumes) from Cloud Storage.
- Secrets never in code/env files — Secret Manager + Cloud Run secret mounting.
- Webhook signature verification (`X-Razorpay-Signature` HMAC) on every Razorpay webhook payload; client-reported checkout success is always re-verified server-side; idempotency on `razorpay_payment_id`/`razorpay_subscription_id` to prevent double-crediting on retried webhooks.
- Audit log table for billing-affecting admin actions.
- GDPR-style data export/delete endpoints for form submissions and account data (important since portfolio contact forms collect third-party PII).

---

## 12. Non-Functional Requirements

- **Availability target:** 99.9% for API and renderer (Cloud Run multi-region optional in phase 2).
- **Performance:** renderer TTFB < 300ms for cached ISR pages; AI generation job median < 20s, with async UX (never block the request thread).
- **Scalability:** stateless Cloud Run services scale 0→N; Postgres read replica introduced when read QPS from renderer's `by-host` lookups grows (mitigated first by Redis caching of published portfolio content, TTL 60–300s, invalidated on publish).
- **Data retention:** form submissions retained per plan (Starter: last 100 per form rolling; Growth/Pro: unlimited, exportable).

---

## 13. Phase Roadmap

**Phase 1 (MVP):** auth, single-template AI generation, manual edit, subdomain claim + publish, 1 contact form type, 3 static plans (manual/Cash-based activation acceptable initially), Razorpay checkout, GCP deploy of API + renderer.

**Phase 2:** custom domains + auto SSL, multiple form types + CSV export, token top-ups, extra-slot purchases, analytics dashboard, version history/rollback.

**Phase 3:** template marketplace, team/collaborator access per portfolio, A/B theme testing, Vertex AI Search for smarter content suggestions, multi-region renderer deployment, white-label option for Pro tier.

---

## 14. Open Decisions to Finalize Before Build

1. Token expiry policy (never expire vs annual expiry).
2. Traffic overage behavior: hard block vs soft-throttle vs auto-upgrade prompt.
3. Whether portfolios can have multiple pages (single-page vs multi-page sites) — affects the renderer's routing complexity.
4. Reserved-subdomain list and profanity/trademark filtering policy for subdomain claims.
5. GST/tax handling for Razorpay invoices (B2C small-business vs registered-business billing).
