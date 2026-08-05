import { useState } from 'react'
import { useAuthStore } from '@/stores/authStore'
import { useMutation } from '@tanstack/react-query'
import api from '@/lib/api'
import { User, Shield, Loader2, Check } from 'lucide-react'
import { motion } from 'framer-motion'

export default function SettingsPage() {
  const { user, setUser } = useAuthStore()
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [phone, setPhone] = useState(user?.phone || '')
  const [saved, setSaved] = useState(false)

  const updateMutation = useMutation({
    mutationFn: (data: { full_name: string; phone: string }) =>
      api.patch('/auth/profile/', data).then((r) => r.data),
    onSuccess: (data) => {
      setUser(data)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  return (
    <div className="space-y-8 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Manage your account settings.</p>
      </div>

      {/* Profile */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass rounded-2xl p-6 space-y-5"
      >
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
            <User className="w-5 h-5 text-primary" />
          </div>
          <h2 className="text-lg font-semibold">Profile</h2>
        </div>

        <div>
          <label className="block text-sm font-medium mb-1.5">Email</label>
          <input
            value={user?.email || ''}
            disabled
            className="w-full px-4 py-2.5 rounded-lg bg-muted text-muted-foreground border border-border text-sm cursor-not-allowed"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1.5">Full Name</label>
          <input
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full px-4 py-2.5 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1.5">Phone</label>
          <input
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="w-full px-4 py-2.5 rounded-lg bg-background border border-border focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none text-sm"
            placeholder="+91 98765 43210"
          />
        </div>

        <button
          onClick={() => updateMutation.mutate({ full_name: fullName, phone })}
          disabled={updateMutation.isPending}
          className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary/90 transition-all disabled:opacity-50"
        >
          {updateMutation.isPending ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : saved ? (
            <Check className="w-4 h-4" />
          ) : null}
          {saved ? 'Saved!' : 'Save Changes'}
        </button>
      </motion.div>

      {/* Security */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="glass rounded-2xl p-6"
      >
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-lg bg-amber-500/10 flex items-center justify-center">
            <Shield className="w-5 h-5 text-amber-400" />
          </div>
          <h2 className="text-lg font-semibold">Security</h2>
        </div>

        <div className="space-y-3">
          <div className="flex items-center justify-between py-2">
            <div>
              <p className="text-sm font-medium">Auth Provider</p>
              <p className="text-xs text-muted-foreground capitalize">{user?.auth_provider || 'email'}</p>
            </div>
          </div>
          <div className="flex items-center justify-between py-2">
            <div>
              <p className="text-sm font-medium">Email Verified</p>
              <p className="text-xs text-muted-foreground">{user?.is_email_verified ? 'Yes' : 'No'}</p>
            </div>
            {user?.is_email_verified ? (
              <span className="px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-xs">Verified</span>
            ) : (
              <button className="px-3 py-1.5 rounded-lg bg-accent text-xs hover:bg-accent/80">Verify</button>
            )}
          </div>
          <div className="pt-2">
            <button className="px-4 py-2 rounded-lg bg-accent text-sm hover:bg-accent/80 transition-colors">
              Change Password
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
