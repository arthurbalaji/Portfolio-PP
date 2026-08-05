"""Seed initial plans and template data."""
from django.core.management.base import BaseCommand
from apps.billing.models import Plan
from apps.portfolios.models import Template


class Command(BaseCommand):
    help = "Seed the database with initial plans and templates"

    def handle(self, *args, **options):
        self._seed_plans()
        self._seed_templates()
        self.stdout.write(self.style.SUCCESS("✓ Seed data created successfully"))

    def _seed_plans(self):
        plans = [
            {
                "code": "STARTER",
                "name": "Starter",
                "price_monthly": 0,
                "price_yearly": 0,
                "max_portfolios": 1,
                "included_tokens_monthly": 30,
                "monthly_traffic_limit": 5000,
                "allows_custom_domain": False,
                "allows_form_export": False,
                "priority_support": False,
            },
            {
                "code": "GROWTH",
                "name": "Growth",
                "price_monthly": 499,
                "price_yearly": 4990,
                "max_portfolios": 3,
                "included_tokens_monthly": 120,
                "monthly_traffic_limit": 50000,
                "allows_custom_domain": True,
                "allows_form_export": True,
                "priority_support": False,
            },
            {
                "code": "PRO",
                "name": "Pro",
                "price_monthly": 1499,
                "price_yearly": 14990,
                "max_portfolios": 10,
                "included_tokens_monthly": 400,
                "monthly_traffic_limit": 999999999,  # Unlimited
                "allows_custom_domain": True,
                "allows_form_export": True,
                "priority_support": True,
            },
        ]

        for plan_data in plans:
            plan, created = Plan.objects.update_or_create(
                code=plan_data["code"],
                defaults=plan_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"  Plan {plan.name}: {status}")

    def _seed_templates(self):
        templates = [
            {
                "name": "Developer Portfolio",
                "slug": "developer",
                "category": "developer",
                "base_structure": {
                    "hero": {
                        "allowed_variants": ["spotlight", "aurora", "animated-gradient"],
                        "prop_schema": {
                            "headline": "string",
                            "subtext": "string",
                            "primaryCta": {"label": "string", "href": "string"},
                            "backgroundVariant": "enum:blue|violet|slate|emerald",
                        },
                    },
                    "about": {
                        "allowed_variants": ["split", "card", "bento"],
                        "prop_schema": {
                            "title": "string",
                            "description": "string",
                            "highlights": "string[]",
                            "imageUrl": "string",
                        },
                    },
                    "projects": {
                        "allowed_variants": ["grid", "3d-cards", "carousel"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "title": "string",
                                "description": "string",
                                "tags": "string[]",
                                "imageUrl": "string",
                                "liveUrl": "string",
                                "githubUrl": "string",
                            }],
                        },
                    },
                    "skills": {
                        "allowed_variants": ["bento-grid", "marquee", "tag-cloud"],
                        "prop_schema": {
                            "title": "string",
                            "categories": [{
                                "name": "string",
                                "skills": "string[]",
                            }],
                        },
                    },
                    "experience": {
                        "allowed_variants": ["timeline", "cards"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "role": "string",
                                "company": "string",
                                "period": "string",
                                "description": "string",
                            }],
                        },
                    },
                    "contact": {
                        "allowed_variants": ["form-with-info", "minimal"],
                        "prop_schema": {
                            "title": "string",
                            "subtitle": "string",
                            "email": "string",
                            "socials": [{"platform": "string", "url": "string"}],
                        },
                    },
                },
            },
            {
                "name": "Designer Portfolio",
                "slug": "designer",
                "category": "designer",
                "base_structure": {
                    "hero": {
                        "allowed_variants": ["aurora", "animated-gradient", "spotlight"],
                        "prop_schema": {
                            "headline": "string",
                            "subtext": "string",
                            "primaryCta": {"label": "string", "href": "string"},
                            "backgroundVariant": "enum:violet|rose|amber",
                        },
                    },
                    "about": {
                        "allowed_variants": ["card", "split", "bento"],
                        "prop_schema": {
                            "title": "string",
                            "description": "string",
                            "highlights": "string[]",
                            "imageUrl": "string",
                        },
                    },
                    "projects": {
                        "allowed_variants": ["3d-cards", "carousel", "grid"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "title": "string",
                                "description": "string",
                                "tags": "string[]",
                                "imageUrl": "string",
                                "liveUrl": "string",
                            }],
                        },
                    },
                    "skills": {
                        "allowed_variants": ["marquee", "bento-grid", "tag-cloud"],
                        "prop_schema": {
                            "title": "string",
                            "categories": [{"name": "string", "skills": "string[]"}],
                        },
                    },
                    "experience": {
                        "allowed_variants": ["cards", "timeline"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "role": "string",
                                "company": "string",
                                "period": "string",
                                "description": "string",
                            }],
                        },
                    },
                    "contact": {
                        "allowed_variants": ["form-with-info", "minimal"],
                        "prop_schema": {
                            "title": "string",
                            "subtitle": "string",
                            "email": "string",
                            "socials": [{"platform": "string", "url": "string"}],
                        },
                    },
                },
            },
            {
                "name": "Generic Portfolio",
                "slug": "generic",
                "category": "generic",
                "base_structure": {
                    "hero": {
                        "allowed_variants": ["spotlight", "aurora", "animated-gradient"],
                        "prop_schema": {
                            "headline": "string",
                            "subtext": "string",
                            "primaryCta": {"label": "string", "href": "string"},
                            "backgroundVariant": "enum:blue|violet|slate",
                        },
                    },
                    "about": {
                        "allowed_variants": ["split", "card", "bento"],
                        "prop_schema": {
                            "title": "string",
                            "description": "string",
                            "highlights": "string[]",
                            "imageUrl": "string",
                        },
                    },
                    "projects": {
                        "allowed_variants": ["grid", "3d-cards", "carousel"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "title": "string",
                                "description": "string",
                                "tags": "string[]",
                                "imageUrl": "string",
                                "liveUrl": "string",
                            }],
                        },
                    },
                    "skills": {
                        "allowed_variants": ["bento-grid", "marquee", "tag-cloud"],
                        "prop_schema": {
                            "title": "string",
                            "categories": [{"name": "string", "skills": "string[]"}],
                        },
                    },
                    "experience": {
                        "allowed_variants": ["timeline", "cards"],
                        "prop_schema": {
                            "title": "string",
                            "items": [{
                                "role": "string",
                                "company": "string",
                                "period": "string",
                                "description": "string",
                            }],
                        },
                    },
                    "contact": {
                        "allowed_variants": ["form-with-info", "minimal"],
                        "prop_schema": {
                            "title": "string",
                            "subtitle": "string",
                            "email": "string",
                            "socials": [{"platform": "string", "url": "string"}],
                        },
                    },
                },
            },
        ]

        for tmpl_data in templates:
            tmpl, created = Template.objects.update_or_create(
                slug=tmpl_data["slug"],
                defaults=tmpl_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"  Template {tmpl.name}: {status}")
