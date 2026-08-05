/**
 * Portfolio store — active portfolio selection.
 */
import { create } from 'zustand'

export interface Portfolio {
  id: string
  name: string
  status: 'draft' | 'generating' | 'published' | 'suspended' | 'archived'
  subdomain: string | null
  content: Record<string, unknown>
  theme_config: Record<string, unknown>
  seo: Record<string, unknown>
  template: { id: number; name: string; slug: string; category: string } | null
  published_at: string | null
  created_at: string
  updated_at: string
}

interface PortfolioState {
  activePortfolio: Portfolio | null
  setActivePortfolio: (portfolio: Portfolio | null) => void
}

export const usePortfolioStore = create<PortfolioState>((set) => ({
  activePortfolio: null,
  setActivePortfolio: (portfolio) => set({ activePortfolio: portfolio }),
}))
