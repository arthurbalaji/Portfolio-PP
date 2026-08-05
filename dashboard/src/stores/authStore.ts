/**
 * Auth store — manages user session state.
 */
import { create } from 'zustand'

export interface User {
  id: string
  email: string
  full_name: string
  phone: string | null
  is_email_verified: boolean
  auth_provider: 'email' | 'google'
  extra_portfolio_slots: number
  created_at: string
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  setUser: (user: User) => void
  setTokens: (tokens: { access: string; refresh: string }) => void
  logout: () => void
  loadFromStorage: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,

  setUser: (user) => {
    localStorage.setItem('user', JSON.stringify(user))
    set({ user, isAuthenticated: true })
  },

  setTokens: (tokens) => {
    localStorage.setItem('tokens', JSON.stringify(tokens))
  },

  logout: () => {
    localStorage.removeItem('tokens')
    localStorage.removeItem('user')
    set({ user: null, isAuthenticated: false })
  },

  loadFromStorage: () => {
    const userStr = localStorage.getItem('user')
    const tokensStr = localStorage.getItem('tokens')

    if (userStr && tokensStr) {
      try {
        const user = JSON.parse(userStr)
        set({ user, isAuthenticated: true })
      } catch {
        localStorage.removeItem('user')
        localStorage.removeItem('tokens')
      }
    }
  },
}))
