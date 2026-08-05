import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { Save, Eye, Globe, Sparkles, ArrowLeft, Loader2, ExternalLink, ChevronDown, ChevronUp } from 'lucide-react'
import { motion } from 'framer-motion'

const SECTION_LABELS: Record<string, string> = {
  hero: '🎯 Hero',
  about: '👤 About',
  projects: '💼 Projects',
  skills: '⚡ Skills',
  experience: '📋 Experience',
  contact: '📧 Contact',
}

export default function PortfolioBuilderPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [expandedSection, setExpandedSection] = useState<string | null>('hero')
  const [editingContent, setEditingContent] = useState<Record<string, any>>({})
  const [hasChanges, setHasChanges] = useState(false)

  const { data: portfolio, isLoading } = useQuery({
    queryKey: ['portfolio', id],
    queryFn: () => api.get(`/portfolios/${id}/`).then((r) => r.data),
    enabled: !!id,
  })

  // Save content
  const saveMutation = useMutation({
    mutationFn: (content: Record<string, any>) =>
      api.patch(`/portfolios/${id}/`, { content }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['portfolio', id] })
      setHasChanges(false)
    },
  })

  // Publish
  const publishMutation = useMutation({
    mutationFn: () => api.post(`/portfolios/${id}/publish/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['portfolio', id] })
      queryClient.invalidateQueries({ queryKey: ['portfolios'] })
    },
  })

  const content = { ...(portfolio?.content || {}), ...editingContent }
  const sections = Object.keys(content).filter((k) => SECTION_LABELS[k])

  const updateField = (section: string, field: string, value: any) => {
    const updated = {
      ...editingContent,
      [section]: {
        ...content[section],
        props: {
          ...content[section]?.props,
          [field]: value,
        },
      },
    }
    setEditingContent(updated)
    setHasChanges(true)
  }

  const handleSave = () => {
    const merged = { ...(portfolio?.content || {}), ...editingContent }
    saveMutation.mutate(merged)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/portfolios')} className="p-2 rounded-lg hover:bg-accent">
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <h1 className="text-xl font-bold">{portfolio?.name}</h1>
            <p className="text-sm text-muted-foreground">
              {portfolio?.subdomain ? `${portfolio.subdomain}.proudlypresents.in` : 'No subdomain'}
              {portfolio?.status === 'published' && (
                <span className="ml-2 text-emerald-400">● Live</span>
              )}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {portfolio?.subdomain && portfolio?.status === 'published' && (
            <a
              href={`http://${portfolio.subdomain}.proudlypresents.in`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-accent text-sm hover:bg-accent/80 transition-colors"
            >
              <ExternalLink className="w-3.5 h-3.5" /> View Live
            </a>
          )}

          <button
            onClick={handleSave}
            disabled={!hasChanges || saveMutation.isPending}
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-accent text-sm font-medium hover:bg-accent/80 transition-colors disabled:opacity-30"
          >
            {saveMutation.isPending ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Save className="w-3.5 h-3.5" />}
            Save
          </button>

          {portfolio?.status !== 'published' && portfolio?.subdomain && (
            <button
              onClick={() => publishMutation.mutate()}
              disabled={publishMutation.isPending}
              className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white text-sm font-medium hover:from-purple-600 hover:to-indigo-700 transition-all disabled:opacity-50"
            >
              {publishMutation.isPending ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Globe className="w-3.5 h-3.5" />}
              Publish
            </button>
          )}
        </div>
      </div>

      {/* Section Editor */}
      <div className="space-y-3">
        {sections.length === 0 ? (
          <div className="glass rounded-xl p-12 text-center">
            <Sparkles className="w-12 h-12 text-primary mx-auto mb-4" />
            <p className="text-muted-foreground">No content yet. Generate content with AI.</p>
          </div>
        ) : (
          sections.map((sectionKey) => {
            const section = content[sectionKey]
            const isExpanded = expandedSection === sectionKey
            const props = section?.props || {}

            return (
              <motion.div
                key={sectionKey}
                layout
                className="glass rounded-xl overflow-hidden"
              >
                <button
                  onClick={() => setExpandedSection(isExpanded ? null : sectionKey)}
                  className="w-full flex items-center justify-between px-5 py-4 hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold">{SECTION_LABELS[sectionKey] || sectionKey}</span>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-accent text-muted-foreground">
                      {section?.variant || 'default'}
                    </span>
                  </div>
                  {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                </button>

                {isExpanded && (
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: 'auto' }}
                    className="px-5 pb-5 space-y-4 border-t border-border pt-4"
                  >
                    {/* Render editable fields based on props */}
                    {Object.entries(props).map(([key, value]) => {
                      if (typeof value === 'string') {
                        const isLong = (value as string).length > 100
                        return (
                          <div key={key}>
                            <label className="block text-sm font-medium text-muted-foreground mb-1.5 capitalize">
                              {key.replace(/([A-Z])/g, ' $1')}
                            </label>
                            {isLong ? (
                              <textarea
                                value={value as string}
                                onChange={(e) => updateField(sectionKey, key, e.target.value)}
                                rows={3}
                                className="w-full px-3 py-2 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm resize-none"
                              />
                            ) : (
                              <input
                                value={value as string}
                                onChange={(e) => updateField(sectionKey, key, e.target.value)}
                                className="w-full px-3 py-2 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm"
                              />
                            )}
                          </div>
                        )
                      }
                      if (Array.isArray(value) && typeof value[0] === 'string') {
                        return (
                          <div key={key}>
                            <label className="block text-sm font-medium text-muted-foreground mb-1.5 capitalize">
                              {key.replace(/([A-Z])/g, ' $1')}
                            </label>
                            <textarea
                              value={(value as string[]).join('\n')}
                              onChange={(e) => updateField(sectionKey, key, e.target.value.split('\n'))}
                              rows={3}
                              className="w-full px-3 py-2 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm resize-none font-mono"
                              placeholder="One item per line"
                            />
                          </div>
                        )
                      }
                      return null
                    })}
                  </motion.div>
                )}
              </motion.div>
            )
          })
        )}
      </div>
    </div>
  )
}
