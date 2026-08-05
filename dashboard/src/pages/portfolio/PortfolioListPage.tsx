import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { Plus, ExternalLink, Edit3, Trash2 } from 'lucide-react'
import { motion } from 'framer-motion'

export default function PortfolioListPage() {
  const { data: portfolios, isLoading } = useQuery({
    queryKey: ['portfolios'],
    queryFn: () => api.get('/portfolios/').then((r) => r.data.results || r.data),
  })

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Portfolios</h1>
          <p className="text-muted-foreground">Manage all your portfolio websites.</p>
        </div>
        <Link
          to="/portfolios/new"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium hover:from-purple-600 hover:to-indigo-700 transition-all text-sm"
        >
          <Plus className="w-4 h-4" />
          New Portfolio
        </Link>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass rounded-xl p-5 h-24 animate-pulse" />
          ))}
        </div>
      ) : portfolios?.length ? (
        <div className="space-y-3">
          {portfolios.map((p: any, i: number) => (
            <motion.div
              key={p.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.05 * i }}
              className="glass rounded-xl p-5 flex items-center justify-between gap-4 hover:border-primary/20 transition-all"
            >
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold truncate">{p.name}</h3>
                <p className="text-sm text-muted-foreground">
                  {p.subdomain ? `${p.subdomain}.proudlypresents.in` : 'No subdomain assigned'}
                </p>
              </div>

              <span className={`px-2.5 py-1 rounded-full text-xs font-medium shrink-0 ${
                p.status === 'published' ? 'bg-emerald-500/10 text-emerald-400' :
                p.status === 'generating' ? 'bg-amber-500/10 text-amber-400' :
                'bg-muted text-muted-foreground'
              }`}>
                {p.status}
              </span>

              <div className="flex items-center gap-2 shrink-0">
                <Link
                  to={`/portfolios/${p.id}/builder`}
                  className="p-2 rounded-lg hover:bg-accent transition-colors"
                  title="Edit"
                >
                  <Edit3 className="w-4 h-4" />
                </Link>
                {p.subdomain && p.status === 'published' && (
                  <a
                    href={`https://${p.subdomain}.proudlypresents.in`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="p-2 rounded-lg hover:bg-accent transition-colors"
                    title="View live"
                  >
                    <ExternalLink className="w-4 h-4" />
                  </a>
                )}
              </div>
            </motion.div>
          ))}
        </div>
      ) : (
        <div className="glass rounded-xl p-12 text-center">
          <p className="text-muted-foreground mb-4">You haven't created any portfolios yet.</p>
          <Link
            to="/portfolios/new"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium"
          >
            <Plus className="w-4 h-4" />
            Create your first portfolio
          </Link>
        </div>
      )}
    </div>
  )
}
