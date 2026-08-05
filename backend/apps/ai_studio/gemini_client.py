"""Vertex AI / Gemini client for portfolio content generation."""
import json
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# Portfolio content JSON schema that Gemini must conform to
PORTFOLIO_CONTENT_SCHEMA = {
    "type": "object",
    "properties": {
        "hero": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "headline": {"type": "string"},
                        "subtext": {"type": "string"},
                        "primaryCta": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "href": {"type": "string"},
                            },
                        },
                        "backgroundVariant": {"type": "string"},
                    },
                },
            },
        },
        "about": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "highlights": {"type": "array", "items": {"type": "string"}},
                        "imageUrl": {"type": "string"},
                    },
                },
            },
        },
        "projects": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "title": {"type": "string"},
                                    "description": {"type": "string"},
                                    "tags": {"type": "array", "items": {"type": "string"}},
                                    "imageUrl": {"type": "string"},
                                    "liveUrl": {"type": "string"},
                                    "githubUrl": {"type": "string"},
                                },
                            },
                        },
                    },
                },
            },
        },
        "skills": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "categories": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "skills": {"type": "array", "items": {"type": "string"}},
                                },
                            },
                        },
                    },
                },
            },
        },
        "experience": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "role": {"type": "string"},
                                    "company": {"type": "string"},
                                    "period": {"type": "string"},
                                    "description": {"type": "string"},
                                },
                            },
                        },
                    },
                },
            },
        },
        "contact": {
            "type": "object",
            "properties": {
                "variant": {"type": "string"},
                "props": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "subtitle": {"type": "string"},
                        "email": {"type": "string"},
                        "socials": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "platform": {"type": "string"},
                                    "url": {"type": "string"},
                                },
                            },
                        },
                    },
                },
            },
        },
    },
}


def build_system_prompt(template=None):
    """Build the system instructions for Gemini."""
    variant_info = ""
    if template and template.base_structure:
        variant_info = f"""
Available component variants per section (you MUST choose one of the allowed_variants for each section):
{json.dumps(template.base_structure, indent=2)}
"""

    return f"""You are an expert portfolio website content generator. Your job is to create compelling, professional portfolio website content based on user preferences.

RULES:
1. Generate content that is professional, engaging, and tailored to the user's role/industry.
2. All text should be concise but impactful — avoid filler words.
3. For a "minimal" tone, keep text short and clean. For "creative", be more expressive and bold. For "professional", maintain a polished corporate tone.
4. Generate realistic but placeholder project entries if the user doesn't provide specific ones.
5. Skills should be relevant to the user's stated role/industry.
6. Experience entries should match the user's background if provided.
7. The hero headline should be attention-grabbing and relevant.
8. Contact section should include placeholder social links.
{variant_info}
OUTPUT FORMAT:
You MUST return a valid JSON object matching the portfolio content schema. Each section must have a "variant" (string) and "props" (object).

Default variants if no template variant catalog is provided:
- hero: "spotlight"
- about: "split"  
- projects: "grid"
- skills: "bento-grid"
- experience: "timeline"
- contact: "form-with-info"
"""


def generate_portfolio_content(preferences, template=None, current_content=None):
    """Call Vertex AI Gemini to generate portfolio content."""
    try:
        import vertexai
        from vertexai.generative_models import GenerativeModel, GenerationConfig

        vertexai.init(
            project=settings.GOOGLE_CLOUD_PROJECT,
            location=settings.VERTEX_AI_LOCATION,
        )

        model = GenerativeModel("gemini-2.5-pro")

        system_prompt = build_system_prompt(template)

        user_prompt = f"Generate a portfolio website for the following user:\n{json.dumps(preferences, indent=2)}"
        if current_content:
            user_prompt += f"\n\nCurrent content (for reference/update):\n{json.dumps(current_content, indent=2)}"

        response = model.generate_content(
            [system_prompt, user_prompt],
            generation_config=GenerationConfig(
                response_mime_type="application/json",
                temperature=0.7,
                max_output_tokens=8192,
            ),
        )

        content = json.loads(response.text)
        return content, None

    except ImportError:
        # Vertex AI not installed — return mock content for development
        logger.warning("Vertex AI SDK not available, returning mock content")
        return _generate_mock_content(preferences), None

    except Exception as e:
        logger.exception(f"AI generation error: {e}")
        return None, str(e)


def _generate_mock_content(preferences):
    """Generate mock portfolio content for development without Vertex AI."""
    role = preferences.get("role", "Full-Stack Developer")
    name = preferences.get("name", "Alex Johnson")
    tone = preferences.get("tone", "professional")

    return {
        "hero": {
            "variant": "spotlight",
            "props": {
                "headline": f"Hi, I'm {name}",
                "subtext": f"A passionate {role} crafting digital experiences that make a difference. I transform complex ideas into elegant, user-centric solutions.",
                "primaryCta": {"label": "View My Work", "href": "#projects"},
                "backgroundVariant": "violet",
            },
        },
        "about": {
            "variant": "split",
            "props": {
                "title": "About Me",
                "description": f"I'm a {role} with over 5 years of experience building modern web applications. I specialize in creating performant, accessible, and beautiful digital products that users love.",
                "highlights": [
                    "5+ years of professional experience",
                    "20+ successful projects delivered",
                    "Open-source contributor",
                    "Continuous learner and tech enthusiast",
                ],
                "imageUrl": "/placeholder-avatar.jpg",
            },
        },
        "projects": {
            "variant": "grid",
            "props": {
                "title": "Featured Projects",
                "items": [
                    {
                        "title": "E-Commerce Platform",
                        "description": "A full-featured e-commerce platform with real-time inventory management, payment processing, and analytics dashboard.",
                        "tags": ["React", "Node.js", "PostgreSQL", "Stripe"],
                        "imageUrl": "/placeholder-project-1.jpg",
                        "liveUrl": "https://example.com",
                        "githubUrl": "https://github.com",
                    },
                    {
                        "title": "Task Management App",
                        "description": "A collaborative task management tool with real-time updates, file sharing, and team chat functionality.",
                        "tags": ["Next.js", "TypeScript", "Prisma", "WebSocket"],
                        "imageUrl": "/placeholder-project-2.jpg",
                        "liveUrl": "https://example.com",
                        "githubUrl": "https://github.com",
                    },
                    {
                        "title": "AI Content Generator",
                        "description": "An AI-powered content generation tool that helps marketers create engaging copy in seconds.",
                        "tags": ["Python", "FastAPI", "OpenAI", "React"],
                        "imageUrl": "/placeholder-project-3.jpg",
                        "liveUrl": "https://example.com",
                        "githubUrl": "https://github.com",
                    },
                ],
            },
        },
        "skills": {
            "variant": "bento-grid",
            "props": {
                "title": "Skills & Technologies",
                "categories": [
                    {"name": "Frontend", "skills": ["React", "Next.js", "TypeScript", "Tailwind CSS", "Framer Motion"]},
                    {"name": "Backend", "skills": ["Python", "Django", "Node.js", "PostgreSQL", "Redis"]},
                    {"name": "DevOps", "skills": ["Docker", "AWS", "GCP", "CI/CD", "Terraform"]},
                    {"name": "Tools", "skills": ["Git", "Figma", "VS Code", "Jira", "Notion"]},
                ],
            },
        },
        "experience": {
            "variant": "timeline",
            "props": {
                "title": "Experience",
                "items": [
                    {
                        "role": f"Senior {role}",
                        "company": "TechCorp Inc.",
                        "period": "2022 — Present",
                        "description": "Leading the frontend architecture for a SaaS platform serving 50K+ users. Implemented micro-frontend architecture and improved load times by 40%.",
                    },
                    {
                        "role": role,
                        "company": "StartupXYZ",
                        "period": "2020 — 2022",
                        "description": "Built and maintained core product features. Led migration from legacy codebase to modern React architecture.",
                    },
                    {
                        "role": f"Junior {role}",
                        "company": "WebAgency Co.",
                        "period": "2018 — 2020",
                        "description": "Developed responsive websites and web applications for diverse clients across multiple industries.",
                    },
                ],
            },
        },
        "contact": {
            "variant": "form-with-info",
            "props": {
                "title": "Get In Touch",
                "subtitle": "Have a project in mind? Let's work together to bring your ideas to life.",
                "email": "hello@example.com",
                "socials": [
                    {"platform": "GitHub", "url": "https://github.com"},
                    {"platform": "LinkedIn", "url": "https://linkedin.com"},
                    {"platform": "Twitter", "url": "https://twitter.com"},
                ],
            },
        },
    }
