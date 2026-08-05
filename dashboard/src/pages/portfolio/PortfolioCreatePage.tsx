import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { Sparkles, CheckCircle2, Loader2, Globe, ArrowLeft, ArrowRight } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

const STEPS = ['Role & Industry', 'Style & Tone', 'Sections', 'Subdomain', 'Generate']

const ROLES = [
  'Full-Stack Developer', 'Frontend Developer', 'Backend Developer',
  'UI/UX Designer', 'Graphic Designer', 'Data Scientist',
  'Product Manager', 'Photographer', 'Writer', 'Freelancer',
  'Marketing Manager', 'Business Consultant',
]

const TONES = [
  { value: 'professional', label: 'Professional', desc: 'Clean, corporate, polished' },
  { value: 'creative', label: 'Creative', desc: 'Bold, expressive, artistic' },
  { value: 'minimal', label: 'Minimal', desc: 'Simple, focused, understated' },
]

const SECTIONS = [
  { key: 'hero', label: 'Hero', default: true },
  { key: 'about', label: 'About Me', default: true },
  { key: 'projects', label: 'Projects', default: true },
  { key: 'skills', label: 'Skills', default: true },
  { key: 'experience', label: 'Experience', default: true },
  { key: 'contact', label: 'Contact', default: true },
]

export default function PortfolioCreatePage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({
    name: '',
    role: '',
    industry: '',
    tone: 'professional',
    sections: SECTIONS.filter((s) => s.default).map((s) => s.key),
    subdomain: '',
    subdomainAvailable: null as boolean | null,
  })
  const [jobId, setJobId] = useState<string | null>(null)
  const [generatingPortfolioId, setGeneratingPortfolioId] = useState<string | null>(null)

  // Subdomain check
  const [subdomainChecking, setSubdomainChecking] = useState(false)
  const checkSubdomain = async (subdomain: string) => {
    if (subdomain.length < 3) return
    setSubdomainChecking(true)
    try {
      const { data } = await api.get(`/domains/check/?subdomain=${subdomain}`)
      setForm((f) => ({ ...f, subdomainAvailable: data.available }))
    } catch {
      setForm((f) => ({ ...f, subdomainAvailable: false }))
    } finally {
      setSubdomainChecking(false)
    }
  }

  // Create portfolio + trigger AI generation
  const createMutation = useMutation({
    mutationFn: async () => {
      // 1. Create portfolio
      const { data: portfolio } = await api.post('/portfolios/', {
        name: form.name || `${form.role} Portfolio`,
      })

      // 2. Claim subdomain
      if (form.subdomain) {
        await api.post('/domains/claim/', {
          subdomain: form.subdomain,
          portfolio_id: portfolio.id,
        })
      }

      // 3. Trigger AI generation
      const { data: aiResult } = await api.post(`/portfolios/${portfolio.id}/ai/generate/`, {
        mode: 'create',
        preferences: {
          name: form.name,
          role: form.role,
          industry: form.industry,
          tone: form.tone,
          sections: form.sections,
        },
      })

      return { portfolio, aiResult }
    },
    onSuccess: ({ portfolio, aiResult }) => {
      setGeneratingPortfolioId(portfolio.id)
      setJobId(aiResult.job?.id)
      queryClient.invalidateQueries({ queryKey: ['portfolios'] })
    },
  })

  // Poll AI job status
  const { data: jobStatus } = useQuery({
    queryKey: ['ai-job', jobId],
    queryFn: () => api.get(`/ai/jobs/${jobId}/`).then((r) => r.data),
    enabled: !!jobId,
    refetchInterval: (query) => {
      const status = query.state.data?.status
      if (status === 'succeeded' || status === 'failed') return false
      return 2000
    },
  })

  const isComplete = jobStatus?.status === 'succeeded'
  const isFailed = jobStatus?.status === 'failed'

  if (isComplete && generatingPortfolioId) {
    setTimeout(() => navigate(`/portfolios/${generatingPortfolioId}/builder`), 1500)
  }

  const canNext = () => {
    switch (step) {
      case 0: return !!form.role
      case 1: return !!form.tone
      case 2: return form.sections.length > 0
      case 3: return form.subdomain.length >= 3 && form.subdomainAvailable === true
      default: return true
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground">
        <ArrowLeft className="w-4 h-4" /> Back
      </button>

      <div>
        <h1 className="text-2xl font-bold">Create Portfolio</h1>
        <p className="text-muted-foreground">Let AI build your portfolio in seconds.</p>
      </div>

      {/* Step Indicator */}
      <div className="flex items-center gap-2">
        {STEPS.map((s, i) => (
          <div key={s} className="flex items-center gap-2">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold transition-all ${
              i < step ? 'bg-primary text-white' :
              i === step ? 'bg-primary/20 text-primary border-2 border-primary' :
              'bg-muted text-muted-foreground'
            }`}>
              {i < step ? <CheckCircle2 className="w-4 h-4" /> : i + 1}
            </div>
            {i < STEPS.length - 1 && <div className={`w-8 h-0.5 ${i < step ? 'bg-primary' : 'bg-border'}`} />}
          </div>
        ))}
      </div>

      {/* Step Content */}
      <AnimatePresence mode="wait">
        <motion.div
          key={step}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          className="glass rounded-2xl p-8"
        >
          {/* Step 0: Role */}
          {step === 0 && (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold">What's your role?</h2>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {ROLES.map((role) => (
                  <button
                    key={role}
                    onClick={() => setForm({ ...form, role, name: `${role} Portfolio` })}
                    className={`px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                      form.role === role
                        ? 'bg-primary text-white'
                        : 'bg-accent hover:bg-accent/80 text-foreground'
                    }`}
                  >
                    {role}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 1: Tone */}
          {step === 1 && (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold">Choose your style</h2>
              <div className="grid gap-3">
                {TONES.map((t) => (
                  <button
                    key={t.value}
                    onClick={() => setForm({ ...form, tone: t.value })}
                    className={`p-4 rounded-xl text-left transition-all ${
                      form.tone === t.value
                        ? 'bg-primary/10 border-2 border-primary'
                        : 'bg-accent hover:bg-accent/80 border-2 border-transparent'
                    }`}
                  >
                    <p className="font-semibold">{t.label}</p>
                    <p className="text-sm text-muted-foreground">{t.desc}</p>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 2: Sections */}
          {step === 2 && (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold">Select sections</h2>
              <div className="grid grid-cols-2 gap-2">
                {SECTIONS.map((s) => (
                  <button
                    key={s.key}
                    onClick={() => {
                      const sections = form.sections.includes(s.key)
                        ? form.sections.filter((k) => k !== s.key)
                        : [...form.sections, s.key]
                      setForm({ ...form, sections })
                    }}
                    className={`px-4 py-3 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
                      form.sections.includes(s.key)
                        ? 'bg-primary/10 text-primary border-2 border-primary/30'
                        : 'bg-accent text-foreground border-2 border-transparent'
                    }`}
                  >
                    {form.sections.includes(s.key) && <CheckCircle2 className="w-4 h-4" />}
                    {s.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 3: Subdomain */}
          {step === 3 && (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold">Choose your URL</h2>
              <div className="flex items-center gap-2">
                <div className="relative flex-1">
                  <input
                    value={form.subdomain}
                    onChange={(e) => {
                      const val = e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, '')
                      setForm({ ...form, subdomain: val, subdomainAvailable: null })
                    }}
                    onBlur={() => form.subdomain && checkSubdomain(form.subdomain)}
                    className="w-full px-4 py-2.5 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm"
                    placeholder="your-name"
                  />
                  {subdomainChecking && (
                    <Loader2 className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 animate-spin text-muted-foreground" />
                  )}
                </div>
                <span className="text-sm text-muted-foreground">.proudlypresents.in</span>
              </div>
              {form.subdomainAvailable === true && (
                <p className="text-sm text-emerald-400 flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" /> Available!
                </p>
              )}
              {form.subdomainAvailable === false && (
                <p className="text-sm text-destructive">This subdomain is taken. Try another.</p>
              )}
            </div>
          )}

          {/* Step 4: Generate */}
          {step === 4 && (
            <div className="text-center py-8">
              {!jobId ? (
                <>
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center mx-auto mb-4">
                    <Sparkles className="w-8 h-8 text-white" />
                  </div>
                  <h2 className="text-lg font-semibold">Ready to generate!</h2>
                  <p className="text-muted-foreground mt-2 mb-6">AI will create your portfolio based on your preferences.</p>
                  <button
                    onClick={() => createMutation.mutate()}
                    disabled={createMutation.isPending}
                    className="inline-flex items-center gap-2 px-6 py-3 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium hover:from-purple-600 hover:to-indigo-700 transition-all disabled:opacity-50"
                  >
                    {createMutation.isPending ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <Sparkles className="w-4 h-4" />
                    )}
                    Generate with AI (20 tokens)
                  </button>
                </>
              ) : isComplete ? (
                <>
                  <div className="w-16 h-16 rounded-2xl bg-emerald-500/10 flex items-center justify-center mx-auto mb-4">
                    <CheckCircle2 className="w-8 h-8 text-emerald-400" />
                  </div>
                  <h2 className="text-lg font-semibold text-emerald-400">Portfolio Generated!</h2>
                  <p className="text-muted-foreground mt-2">Redirecting to builder...</p>
                </>
              ) : isFailed ? (
                <>
                  <h2 className="text-lg font-semibold text-destructive">Generation Failed</h2>
                  <p className="text-muted-foreground mt-2">{jobStatus?.error_message || 'Something went wrong.'}</p>
                  <button
                    onClick={() => { setJobId(null); createMutation.reset() }}
                    className="mt-4 px-4 py-2 rounded-lg bg-accent text-foreground"
                  >
                    Try Again
                  </button>
                </>
              ) : (
                <>
                  <Loader2 className="w-12 h-12 animate-spin text-primary mx-auto mb-4" />
                  <h2 className="text-lg font-semibold">Generating your portfolio...</h2>
                  <p className="text-muted-foreground mt-2">AI is crafting your perfect portfolio. This takes 10–20 seconds.</p>
                </>
              )}
            </div>
          )}
        </motion.div>
      </AnimatePresence>

      {/* Navigation */}
      {step < 4 && (
        <div className="flex justify-between">
          <button
            onClick={() => setStep((s) => Math.max(0, s - 1))}
            disabled={step === 0}
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm text-muted-foreground hover:text-foreground disabled:opacity-30"
          >
            <ArrowLeft className="w-4 h-4" /> Back
          </button>
          <button
            onClick={() => setStep((s) => Math.min(4, s + 1))}
            disabled={!canNext()}
            className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary/90 disabled:opacity-30 transition-all"
          >
            Next <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  )
}
