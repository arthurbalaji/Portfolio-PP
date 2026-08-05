'use client'

interface ExperienceItem {
  role: string
  company: string
  period: string
  description: string
}

interface ExperienceProps {
  title: string
  items: ExperienceItem[]
  variant?: string
}

export default function ExperienceSection({ title, items, variant }: ExperienceProps) {
  return (
    <section id="experience" className="py-24 px-6 bg-[var(--card)]/50">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-3xl sm:text-4xl font-bold mb-12 text-center">{title}</h2>

        <div className="relative">
          {/* Timeline line */}
          <div className="absolute left-8 top-0 bottom-0 w-px bg-[var(--border)]" />

          <div className="space-y-8">
            {items.map((item, i) => (
              <div key={i} className="relative pl-20">
                {/* Timeline dot */}
                <div className="absolute left-6 top-2 w-4 h-4 rounded-full border-2 border-[var(--primary)] bg-[var(--background)]" />

                <div className="rounded-2xl border border-[var(--border)] bg-[var(--background)] p-6 hover:border-[var(--primary)]/20 transition-all">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
                    <div>
                      <h3 className="font-semibold text-lg">{item.role}</h3>
                      <p className="text-[var(--primary-light)] text-sm">{item.company}</p>
                    </div>
                    <span className="text-xs text-[var(--muted)] bg-[var(--card)] px-3 py-1 rounded-full whitespace-nowrap">
                      {item.period}
                    </span>
                  </div>
                  <p className="text-sm text-[var(--muted)] leading-relaxed">{item.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
