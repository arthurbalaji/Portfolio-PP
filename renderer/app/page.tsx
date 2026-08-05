import { headers } from 'next/headers'
import { resolvePortfolio } from '@/lib/tenant'
import HeroSection from '@/components/sections/HeroSection'
import AboutSection from '@/components/sections/AboutSection'
import ProjectsSection from '@/components/sections/ProjectsSection'
import SkillsSection from '@/components/sections/SkillsSection'
import ExperienceSection from '@/components/sections/ExperienceSection'
import ContactSection from '@/components/sections/ContactSection'
import NotFound from './not-found'
import type { Metadata } from 'next'

export async function generateMetadata(): Promise<Metadata> {
  const headersList = headers()
  const host = headersList.get('host') || 'localhost'
  const portfolio = await resolvePortfolio(host)

  if (!portfolio) return { title: 'Portfolio Not Found' }

  return {
    title: portfolio.seo?.title || portfolio.name,
    description: portfolio.seo?.description || `Portfolio by ${portfolio.name}`,
    openGraph: {
      title: portfolio.seo?.title || portfolio.name,
      description: portfolio.seo?.description || '',
      images: portfolio.seo?.og_image ? [portfolio.seo.og_image] : [],
    },
  }
}

export default async function PortfolioPage() {
  const headersList = headers()
  const host = headersList.get('host') || 'localhost'

  // For local dev, use a mock portfolio
  let portfolio = await resolvePortfolio(host)

  // Local dev fallback — show a demo portfolio
  if (!portfolio && (host.includes('localhost') || host.includes('127.0.0.1'))) {
    portfolio = getDemoPortfolio()
  }

  if (!portfolio) {
    return <NotFound />
  }

  const content = portfolio.content
  const sections = ['hero', 'about', 'projects', 'skills', 'experience', 'contact']

  return (
    <main className="min-h-screen">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-[var(--background)]/80 backdrop-blur-xl border-b border-[var(--border)]">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <span className="font-bold text-lg">{portfolio.name}</span>
          <div className="hidden sm:flex items-center gap-6 text-sm text-[var(--muted)]">
            {sections.filter((s) => content[s]).map((s) => (
              <a key={s} href={`#${s}`} className="hover:text-white transition-colors capitalize">
                {s}
              </a>
            ))}
          </div>
        </div>
      </nav>

      <div className="pt-16">
        {content.hero && <HeroSection {...content.hero.props} variant={content.hero.variant} />}
        {content.about && <AboutSection {...content.about.props} variant={content.about.variant} />}
        {content.projects && <ProjectsSection {...content.projects.props} variant={content.projects.variant} />}
        {content.skills && <SkillsSection {...content.skills.props} variant={content.skills.variant} />}
        {content.experience && <ExperienceSection {...content.experience.props} variant={content.experience.variant} />}
        {content.contact && <ContactSection {...content.contact.props} variant={content.contact.variant} portfolioId={portfolio.id} />}
      </div>

      {/* Footer */}
      <footer className="border-t border-[var(--border)] py-8 px-6 text-center text-sm text-[var(--muted)]">
        <p>Built with <a href="https://portfolio.proudlypresents.in" className="text-[var(--primary)] hover:underline">ProudlyPresents.in</a></p>
      </footer>
    </main>
  )
}

function getDemoPortfolio() {
  return {
    id: 'demo',
    name: 'Alex Johnson',
    content: {
      hero: {
        variant: 'spotlight',
        props: {
          headline: "Hi, I'm Alex Johnson",
          subtext: 'A passionate Full-Stack Developer crafting digital experiences that make a difference.',
          primaryCta: { label: 'View My Work', href: '#projects' },
          backgroundVariant: 'violet',
        },
      },
      about: {
        variant: 'split',
        props: {
          title: 'About Me',
          description: "I'm a Full-Stack Developer with over 5 years of experience building modern web applications. I specialize in creating performant, accessible, and beautiful digital products.",
          highlights: ['5+ years experience', '20+ projects delivered', 'Open-source contributor', 'Tech enthusiast'],
        },
      },
      projects: {
        variant: 'grid',
        props: {
          title: 'Featured Projects',
          items: [
            { title: 'E-Commerce Platform', description: 'Full-featured e-commerce with real-time inventory.', tags: ['React', 'Node.js', 'PostgreSQL'], liveUrl: '#', githubUrl: '#' },
            { title: 'Task Manager', description: 'Collaborative task management with real-time updates.', tags: ['Next.js', 'TypeScript', 'Prisma'], liveUrl: '#', githubUrl: '#' },
            { title: 'AI Content Tool', description: 'AI-powered content generation for marketers.', tags: ['Python', 'FastAPI', 'React'], liveUrl: '#', githubUrl: '#' },
          ],
        },
      },
      skills: {
        variant: 'bento-grid',
        props: {
          title: 'Skills & Technologies',
          categories: [
            { name: 'Frontend', skills: ['React', 'Next.js', 'TypeScript', 'Tailwind CSS'] },
            { name: 'Backend', skills: ['Python', 'Django', 'Node.js', 'PostgreSQL'] },
            { name: 'DevOps', skills: ['Docker', 'AWS', 'GCP', 'CI/CD'] },
          ],
        },
      },
      experience: {
        variant: 'timeline',
        props: {
          title: 'Experience',
          items: [
            { role: 'Senior Developer', company: 'TechCorp', period: '2022 — Present', description: 'Leading frontend architecture for a SaaS platform.' },
            { role: 'Developer', company: 'StartupXYZ', period: '2020 — 2022', description: 'Built core product features and led migration to modern stack.' },
          ],
        },
      },
      contact: {
        variant: 'form-with-info',
        props: {
          title: 'Get In Touch',
          subtitle: 'Have a project in mind? Let\'s work together.',
          email: 'hello@example.com',
          socials: [
            { platform: 'GitHub', url: 'https://github.com' },
            { platform: 'LinkedIn', url: 'https://linkedin.com' },
          ],
        },
      },
    },
    theme_config: {},
    seo: { title: 'Alex Johnson — Full-Stack Developer' },
    template: null,
    subdomain: 'demo',
    custom_domain: null,
  }
}
