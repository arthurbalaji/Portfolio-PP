export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-[var(--background)]">
      <div className="text-center px-6">
        <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-purple-500/20 to-indigo-600/20 flex items-center justify-center mx-auto mb-6">
          <span className="text-4xl">🔍</span>
        </div>
        <h1 className="text-3xl font-bold mb-2">Portfolio Not Found</h1>
        <p className="text-[var(--muted)] max-w-md mx-auto mb-8">
          This subdomain hasn't been claimed yet, or the portfolio is not published.
        </p>
        <a
          href="https://portfolio.proudlypresents.in"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-lg bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-medium hover:from-purple-600 hover:to-indigo-700 transition-all"
        >
          Create your own portfolio →
        </a>
      </div>
    </div>
  )
}
