import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { ArrowLeft, Download } from 'lucide-react'

export default function FormSubmissionsPage() {
  const { id: portfolioId, formId } = useParams()

  const { data: submissions, isLoading } = useQuery({
    queryKey: ['submissions', formId],
    queryFn: () =>
      api.get(`/portfolios/${portfolioId}/forms/${formId}/submissions/`).then((r) => r.data.results || r.data),
    enabled: !!formId,
  })

  return (
    <div className="space-y-6 max-w-5xl">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link to={`/portfolios/${portfolioId}/forms`} className="p-2 rounded-lg hover:bg-accent">
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div>
            <h1 className="text-2xl font-bold">Submissions</h1>
            <p className="text-muted-foreground">{submissions?.length || 0} total submissions</p>
          </div>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent text-sm hover:bg-accent/80">
          <Download className="w-4 h-4" /> Export CSV
        </button>
      </div>

      <div className="glass rounded-xl overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center text-muted-foreground">Loading submissions...</div>
        ) : submissions?.length ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left px-4 py-3 font-medium text-muted-foreground">Data</th>
                  <th className="text-left px-4 py-3 font-medium text-muted-foreground">IP</th>
                  <th className="text-left px-4 py-3 font-medium text-muted-foreground">Date</th>
                  <th className="text-left px-4 py-3 font-medium text-muted-foreground">Spam</th>
                </tr>
              </thead>
              <tbody>
                {submissions.map((sub: any) => (
                  <tr key={sub.id} className="border-b border-border/50 last:border-0">
                    <td className="px-4 py-3">
                      <pre className="text-xs bg-accent rounded p-2 max-w-md overflow-auto">
                        {JSON.stringify(sub.data, null, 2)}
                      </pre>
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{sub.ip_address || '—'}</td>
                    <td className="px-4 py-3 text-muted-foreground">
                      {new Date(sub.created_at).toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      {sub.is_spam ? (
                        <span className="px-2 py-0.5 rounded-full bg-destructive/10 text-destructive text-xs">Spam</span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-xs">Clean</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="p-8 text-center text-muted-foreground">No submissions yet.</div>
        )}
      </div>
    </div>
  )
}
