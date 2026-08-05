import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useAuthStore } from '@/stores/authStore'
import api from '@/lib/api'
import { Plus, ExternalLink, Eye, Sparkles, Coins, FolderOpen } from 'lucide-react'
import { motion } from 'framer-motion'

export default function DashboardHome() {
  const user = useAuthStore((s) => s.user)

  const { data: portfolios, isLoading } = useQuery({
    queryKey: ['portfolios'],
    queryFn: () => api.get('/portfolios/').then((r) => r.data.results || r.data),
  })

  const { data: wallet } = useQuery({
    queryKey: ['wallet'],
    queryFn: () => api.get('/billing/wallet/').then((r) => r.data),
  })

  const { data: subscription } = useQuery({
    queryKey: ['subscription'],
    queryFn: () => api.get('/billing/subscription/').then((r) => r.data),
    retry: false,
  })

  return (
    <div className="space-y-8">
      {/* Welcome Header */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col sm:flex-row sm:items-center justify-between gap-4"
      >
        <div>
          <h1 className="text-3xl font-bold">
            Welcome back, <span className="gradient-text">{user?.full_name?.split(' ')[0]}</span>
          </h1>
          <p className="text-muted-foreground mt-1">Here&apos;s what&apos;s happening with your portfolios.</p>
        </div>
        <Link
          to="/portfolios/new"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium hover:from-purple-600 hover:to-indigo-700 transition-all duration-200 text-sm"
        >
          <Plus className="w-4 h-4" />
          New Portfolio
        </Link>
      </motion.div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass rounded-xl p-5"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-purple-500/10 flex items-center justify-center">
              <FolderOpen className="w-5 h-5 text-purple-400" />
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Portfolios</p>
              <p className="text-2xl font-bold">{portfolios?.length || 0}</p>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass rounded-xl p-5"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-amber-500/10 flex items-center justify-center">
              <Coins className="w-5 h-5 text-amber-400" />
            </div>
            <div>
              <p className="text-sm text-muted-foreground">AI Tokens</p>
              <p className="text-2xl font-bold">{wallet?.balance ?? 0}</p>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass rounded-xl p-5"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-emerald-500/10 flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-emerald-400" />
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Current Plan</p>
              <p className="text-2xl font-bold">{subscription?.plan?.name || 'Starter'}</p>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Portfolio Grid */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Your Portfolios</h2>
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="glass rounded-xl p-5 h-48 animate-pulse" />
            ))}
          </div>
        ) : portfolios?.length ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {portfolios.map((p: any, i: number) => (
              <motion.div
                key={p.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * i }}
              >
                <Link
                  to={`/portfolios/${p.id}/builder`}
                  className="glass rounded-xl p-5 block hover:border-primary/30 transition-all duration-200 group"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="font-semibold text-lg group-hover:text-primary transition-colors">
                        {p.name}
                      </h3>
                      <p className="text-sm text-muted-foreground mt-1">
                        {p.subdomain ? `${p.subdomain}.proudlypresents.in` : 'No subdomain'}
                      </p>
                    </div>
                    <span className={`px-2.5 py-1 rounded-full text-xs font-medium ${
                      p.status === 'published' ? 'bg-emerald-500/10 text-emerald-400' :
                      p.status === 'generating' ? 'bg-amber-500/10 text-amber-400' :
                      'bg-muted text-muted-foreground'
                    }`}>
                      {p.status}
                    </span>
                  </div>

                  <div className="flex items-center gap-3 mt-4 text-xs text-muted-foreground">
                    <span className="flex items-center gap-1">
                      <Eye className="w-3 h-3" /> Preview
                    </span>
                    {p.subdomain && p.status === 'published' && (
                      <span className="flex items-center gap-1">
                        <ExternalLink className="w-3 h-3" /> Live
                      </span>
                    )}
                  </div>
                </Link>
              </motion.div>
            ))}

            {/* New Portfolio Card */}
            <Link
              to="/portfolios/new"
              className="glass rounded-xl p-5 flex flex-col items-center justify-center gap-3 h-[140px] border-dashed border-2 border-border hover:border-primary/30 transition-all group"
            >
              <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center group-hover:bg-primary/20 transition-colors">
                <Plus className="w-5 h-5 text-primary" />
              </div>
              <span className="text-sm text-muted-foreground group-hover:text-foreground">Create new portfolio</span>
            </Link>
          </div>
        ) : (
          <div className="glass rounded-xl p-12 text-center">
            <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <Sparkles className="w-8 h-8 text-primary" />
            </div>
            <h3 className="text-lg font-semibold">No portfolios yet</h3>
            <p className="text-muted-foreground mt-2 mb-6">Create your first AI-powered portfolio in minutes.</p>
            <Link
              to="/portfolios/new"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium hover:from-purple-600 hover:to-indigo-700 transition-all"
            >
              <Sparkles className="w-4 h-4" />
              Create your first portfolio
            </Link>
          </div>
        )}
      </div>
    </div>
  )
}
