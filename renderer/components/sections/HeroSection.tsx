'use client'

interface HeroProps {
  headline: string
  subtext: string
  primaryCta?: { label: string; href: string }
  backgroundVariant?: string
  variant?: string
}

const GRADIENT_MAP: Record<string, string> = {
  violet: 'from-violet-600/20 via-purple-600/10 to-transparent',
  blue: 'from-blue-600/20 via-cyan-600/10 to-transparent',
  slate: 'from-slate-600/20 via-zinc-600/10 to-transparent',
  emerald: 'from-emerald-600/20 via-teal-600/10 to-transparent',
  rose: 'from-rose-600/20 via-pink-600/10 to-transparent',
  amber: 'from-amber-600/20 via-orange-600/10 to-transparent',
}

export default function HeroSection({ headline, subtext, primaryCta, backgroundVariant = 'violet' }: HeroProps) {
  const gradient = GRADIENT_MAP[backgroundVariant] || GRADIENT_MAP.violet

  return (
    <section id="hero" className="relative min-h-[90vh] flex items-center justify-center overflow-hidden">
      {/* Background effects */}
      <div className={`absolute inset-0 bg-gradient-to-b ${gradient}`} />
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[600px] h-[600px] bg-[var(--primary)] rounded-full blur-[150px] opacity-10" />

      {/* Animated grid */}
      <div className="absolute inset-0 opacity-[0.02]" style={{
        backgroundImage: 'linear-gradient(rgba(255,255,255,0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.1) 1px, transparent 1px)',
        backgroundSize: '60px 60px',
      }} />

      <div className="relative z-10 max-w-4xl mx-auto px-6 text-center">
        <h1 className="text-4xl sm:text-5xl md:text-7xl font-bold leading-tight tracking-tight mb-6">
          {headline}
        </h1>
        <p className="text-lg sm:text-xl text-[var(--muted)] max-w-2xl mx-auto mb-8 leading-relaxed">
          {subtext}
        </p>
        {primaryCta && (
          <a
            href={primaryCta.href}
            className="inline-flex items-center gap-2 px-8 py-3.5 rounded-full bg-[var(--primary)] text-white font-medium hover:opacity-90 transition-all text-lg"
          >
            {primaryCta.label}
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </a>
        )}
      </div>
    </section>
  )
}
