'use client'

import { useState } from 'react'

interface Social {
  platform: string
  url: string
}

interface ContactProps {
  title: string
  subtitle?: string
  email?: string
  socials?: Social[]
  variant?: string
  portfolioId?: string
}

const SOCIAL_ICONS: Record<string, string> = {
  github: '🐙',
  linkedin: '💼',
  twitter: '🐦',
  instagram: '📷',
  youtube: '▶️',
  dribbble: '🏀',
  default: '🔗',
}

export default function ContactSection({ title, subtitle, email, socials, portfolioId }: ContactProps) {
  const [form, setForm] = useState({ name: '', email: '', message: '' })
  const [submitted, setSubmitted] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      // In production, this would POST to the Django API
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      await fetch(`${API_URL}/api/public/forms/${portfolioId}/submit/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ data: form, honeypot: '' }),
      })
    } catch {
      // Silently fail for now
    }

    setSubmitted(true)
    setLoading(false)
  }

  return (
    <section id="contact" className="py-24 px-6">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-3xl sm:text-4xl font-bold mb-3">{title}</h2>
          {subtitle && <p className="text-[var(--muted)] text-lg">{subtitle}</p>}
        </div>

        <div className="grid md:grid-cols-2 gap-12">
          {/* Contact Form */}
          <div className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-8">
            {submitted ? (
              <div className="text-center py-12">
                <div className="text-4xl mb-4">✉️</div>
                <h3 className="text-lg font-semibold mb-2">Message Sent!</h3>
                <p className="text-[var(--muted)] text-sm">Thank you for reaching out. I&apos;ll get back to you soon.</p>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-1.5">Name</label>
                  <input
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    required
                    className="w-full px-4 py-2.5 rounded-lg bg-[var(--background)] border border-[var(--border)] focus:border-[var(--primary)] outline-none text-sm transition-colors"
                    placeholder="Your name"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1.5">Email</label>
                  <input
                    type="email"
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                    required
                    className="w-full px-4 py-2.5 rounded-lg bg-[var(--background)] border border-[var(--border)] focus:border-[var(--primary)] outline-none text-sm transition-colors"
                    placeholder="you@example.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1.5">Message</label>
                  <textarea
                    value={form.message}
                    onChange={(e) => setForm({ ...form, message: e.target.value })}
                    required
                    rows={4}
                    className="w-full px-4 py-2.5 rounded-lg bg-[var(--background)] border border-[var(--border)] focus:border-[var(--primary)] outline-none text-sm transition-colors resize-none"
                    placeholder="Your message..."
                  />
                </div>
                {/* Hidden honeypot field */}
                <input type="text" name="honeypot" style={{ display: 'none' }} tabIndex={-1} />
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-lg bg-[var(--primary)] text-white font-medium hover:opacity-90 transition-all disabled:opacity-50"
                >
                  {loading ? 'Sending...' : 'Send Message'}
                </button>
              </form>
            )}
          </div>

          {/* Contact Info */}
          <div className="space-y-8">
            {email && (
              <div>
                <h3 className="font-semibold mb-2">Email</h3>
                <a href={`mailto:${email}`} className="text-[var(--primary)] hover:underline">
                  {email}
                </a>
              </div>
            )}

            {socials && socials.length > 0 && (
              <div>
                <h3 className="font-semibold mb-4">Connect</h3>
                <div className="space-y-3">
                  {socials.map((social, i) => {
                    const icon = SOCIAL_ICONS[social.platform.toLowerCase()] || SOCIAL_ICONS.default
                    return (
                      <a
                        key={i}
                        href={social.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center gap-3 px-4 py-3 rounded-xl border border-[var(--border)] hover:border-[var(--primary)]/30 transition-all group"
                      >
                        <span className="text-xl">{icon}</span>
                        <span className="text-sm group-hover:text-[var(--primary)] transition-colors">
                          {social.platform}
                        </span>
                      </a>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
