'use client'

interface SkillCategory {
  name: string
  skills: string[]
}

interface SkillsProps {
  title: string
  categories: SkillCategory[]
  variant?: string
}

export default function SkillsSection({ title, categories, variant }: SkillsProps) {
  return (
    <section id="skills" className="py-24 px-6">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-3xl sm:text-4xl font-bold mb-12 text-center">{title}</h2>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {categories.map((cat, i) => (
            <div
              key={i}
              className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 hover:border-[var(--primary)]/20 transition-all"
            >
              <h3 className="font-semibold text-lg mb-4 text-[var(--primary-light)]">{cat.name}</h3>
              <div className="flex flex-wrap gap-2">
                {cat.skills.map((skill, j) => (
                  <span
                    key={j}
                    className="px-3 py-1.5 rounded-lg bg-[var(--background)] border border-[var(--border)] text-sm hover:border-[var(--primary)]/30 transition-colors"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
