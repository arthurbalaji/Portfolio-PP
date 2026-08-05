/**
 * Tenant resolution — resolve portfolio data from the Host header.
 */
const API_URL = process.env.API_URL || 'http://localhost:8000'

export interface PortfolioData {
  id: string
  name: string
  content: Record<string, any>
  theme_config: Record<string, any>
  seo: Record<string, any>
  template: { id: number; name: string; slug: string; category: string } | null
  subdomain: string
  custom_domain: string | null
}

export async function resolvePortfolio(host: string): Promise<PortfolioData | null> {
  try {
    const res = await fetch(
      `${API_URL}/api/public/portfolios/by-host/?host=${encodeURIComponent(host)}`,
      { next: { revalidate: 60 } }
    )

    if (!res.ok) return null
    return res.json()
  } catch (error) {
    console.error('Failed to resolve portfolio:', error)
    return null
  }
}
