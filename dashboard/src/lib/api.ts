/**
 * API client with JWT auth interceptors.
 */
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || ''

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: { 'Content-Type': 'application/json' },
})

// ─── Request interceptor: attach access token ───
api.interceptors.request.use((config) => {
  const tokens = localStorage.getItem('tokens')
  if (tokens) {
    const { access } = JSON.parse(tokens)
    if (access) {
      config.headers.Authorization = `Bearer ${access}`
    }
  }
  return config
})

// ─── Response interceptor: auto-refresh on 401 ───
let isRefreshing = false
let failedQueue: Array<{
  resolve: (value: unknown) => void
  reject: (reason?: unknown) => void
}> = []

const processQueue = (error: unknown, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`
            return api(originalRequest)
          })
          .catch((err) => Promise.reject(err))
      }

      originalRequest._retry = true
      isRefreshing = true

      try {
        const tokens = localStorage.getItem('tokens')
        if (!tokens) throw new Error('No tokens')

        const { refresh } = JSON.parse(tokens)
        const response = await axios.post(`${API_URL}/api/auth/token/refresh/`, {
          refresh,
        })

        const newTokens = {
          access: response.data.access,
          refresh: response.data.refresh || refresh,
        }
        localStorage.setItem('tokens', JSON.stringify(newTokens))
        processQueue(null, newTokens.access)

        originalRequest.headers.Authorization = `Bearer ${newTokens.access}`
        return api(originalRequest)
      } catch (refreshError) {
        processQueue(refreshError, null)
        localStorage.removeItem('tokens')
        localStorage.removeItem('user')
        window.location.href = '/login'
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

export default api
