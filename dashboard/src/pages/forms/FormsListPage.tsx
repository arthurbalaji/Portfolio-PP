import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { FileText, Plus, ArrowLeft } from 'lucide-react'
import { motion } from 'framer-motion'

export default function FormsListPage() {
  const { id: portfolioId } = useParams()

  const { data: forms, isLoading } = useQuery({
    queryKey: ['forms', portfolioId],
    queryFn: () => api.get(`/portfolios/${portfolioId}/forms/`).then((r) => r.data.results || r.data),
    enabled: !!portfolioId,
  })

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="flex items-center gap-3">
        <Link to={`/portfolios/${portfolioId}/builder`} className="p-2 rounded-lg hover:bg-accent">
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold">Forms</h1>
          <p className="text-muted-foreground">Manage forms for this portfolio.</p>
        </div>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2].map((i) => <div key={i} className="glass rounded-xl h-20 animate-pulse" />)}
        </div>
      ) : forms?.length ? (
        <div className="space-y-3">
          {forms.map((form: any, i: number) => (
            <motion.div
              key={form.id}
              initial={{ opacity: 0, y: 5 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 * i }}
            >
              <Link
                to={`/portfolios/${portfolioId}/forms/${form.id}/submissions`}
                className="glass rounded-xl p-5 flex items-center justify-between hover:border-primary/20 transition-all block"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
                    <FileText className="w-5 h-5 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-semibold">{form.name}</h3>
                    <p className="text-sm text-muted-foreground capitalize">{form.purpose.replace('_', ' ')}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold">{form.submissions_count || 0}</p>
                  <p className="text-xs text-muted-foreground">submissions</p>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      ) : (
        <div className="glass rounded-xl p-12 text-center">
          <FileText className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
          <p className="text-muted-foreground">No forms yet. Forms are created automatically when you generate a portfolio with AI.</p>
        </div>
      )}
    </div>
  )
}
