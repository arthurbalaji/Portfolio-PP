'use client'

interface ProjectItem {
  title: string
  description: string
  tags?: string[]
  imageUrl?: string
  liveUrl?: string
  githubUrl?: string
}

interface ProjectsProps {
  title: string
  items: ProjectItem[]
  variant?: string
}

export default function ProjectsSection({ title, items, variant }: ProjectsProps) {
  return (
    <section id="projects" className="py-24 px-6 bg-[var(--card)]/50">
      <div className="max-w-6xl mx-auto">
        <h2 className="text-3xl sm:text-4xl font-bold mb-12 text-center">{title}</h2>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {items.map((project, i) => (
            <div
              key={i}
              className="group relative rounded-2xl border border-[var(--border)] bg-[var(--background)] p-6 hover:border-[var(--primary)]/30 transition-all duration-300 hover:-translate-y-1"
            >
              {/* Gradient hover glow */}
              <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-[var(--primary)]/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

              <div className="relative z-10">
                <h3 className="text-lg font-semibold mb-2 group-hover:text-[var(--primary)] transition-colors">
                  {project.title}
                </h3>
                <p className="text-sm text-[var(--muted)] mb-4 line-clamp-3">
                  {project.description}
                </p>

                {project.tags && (
                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {project.tags.map((tag, j) => (
                      <span
                        key={j}
                        className="px-2 py-0.5 rounded-full bg-[var(--primary)]/10 text-[var(--primary-light)] text-xs"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                )}

                <div className="flex items-center gap-3 text-sm">
                  {project.liveUrl && (
                    <a href={project.liveUrl} target="_blank" rel="noopener noreferrer" className="text-[var(--primary)] hover:underline">
                      Live Demo →
                    </a>
                  )}
                  {project.githubUrl && (
                    <a href={project.githubUrl} target="_blank" rel="noopener noreferrer" className="text-[var(--muted)] hover:text-white">
                      GitHub
                    </a>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
