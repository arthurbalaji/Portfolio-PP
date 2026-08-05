'use client'

interface AboutProps {
  title: string
  description: string
  highlights?: string[]
  imageUrl?: string
  variant?: string
}

export default function AboutSection({ title, description, highlights, variant }: AboutProps) {
  return (
    <section id="about" className="py-24 px-6">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-3xl sm:text-4xl font-bold mb-12 text-center">{title}</h2>

        <div className="grid md:grid-cols-2 gap-12 items-center">
          <div>
            <p className="text-[var(--muted)] text-lg leading-relaxed">{description}</p>
            {highlights && highlights.length > 0 && (
              <ul className="mt-8 space-y-3">
                {highlights.map((h, i) => (
                  <li key={i} className="flex items-center gap-3 text-sm">
                    <span className="w-2 h-2 rounded-full bg-[var(--primary)]" />
                    {h}
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Decorative card */}
          <div className="relative">
            <div className="aspect-square rounded-2xl bg-gradient-to-br from-[var(--primary)]/10 to-transparent border border-[var(--border)] flex items-center justify-center">
              <div className="text-center p-8">
                <div className="w-24 h-24 rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 mx-auto mb-4 flex items-center justify-center text-3xl font-bold text-white">
                  {highlights?.length || 0}+
                </div>
                <p className="text-[var(--muted)] text-sm">Years of experience & highlights</p>
              </div>
            </div>
            <div className="absolute -top-4 -right-4 w-20 h-20 bg-[var(--primary)] rounded-2xl opacity-5 blur-xl" />
          </div>
        </div>
      </div>
    </section>
  )
}
