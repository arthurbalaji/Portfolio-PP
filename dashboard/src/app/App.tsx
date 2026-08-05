import { useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import DashboardLayout from '@/components/layout/DashboardLayout'
import LoginPage from '@/pages/auth/LoginPage'
import SignupPage from '@/pages/auth/SignupPage'
import DashboardHome from '@/pages/dashboard/DashboardHome'
import PortfolioListPage from '@/pages/portfolio/PortfolioListPage'
import PortfolioCreatePage from '@/pages/portfolio/PortfolioCreatePage'
import PortfolioBuilderPage from '@/pages/portfolio/PortfolioBuilderPage'
import PlansPage from '@/pages/billing/PlansPage'
import TokensPage from '@/pages/billing/TokensPage'
import FormsListPage from '@/pages/forms/FormsListPage'
import FormSubmissionsPage from '@/pages/forms/FormSubmissionsPage'
import SettingsPage from '@/pages/settings/SettingsPage'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />
}

export default function App() {
  const loadFromStorage = useAuthStore((s) => s.loadFromStorage)

  useEffect(() => {
    loadFromStorage()
  }, [loadFromStorage])

  return (
    <Routes>
      {/* Auth (public) */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignupPage />} />

      {/* Dashboard (protected) */}
      <Route
        path="/*"
        element={
          <PrivateRoute>
            <DashboardLayout />
          </PrivateRoute>
        }
      >
        <Route index element={<DashboardHome />} />
        <Route path="portfolios" element={<PortfolioListPage />} />
        <Route path="portfolios/new" element={<PortfolioCreatePage />} />
        <Route path="portfolios/:id/builder" element={<PortfolioBuilderPage />} />
        <Route path="portfolios/:id/forms" element={<FormsListPage />} />
        <Route path="portfolios/:id/forms/:formId/submissions" element={<FormSubmissionsPage />} />
        <Route path="billing/plans" element={<PlansPage />} />
        <Route path="billing/tokens" element={<TokensPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
    </Routes>
  )
}
