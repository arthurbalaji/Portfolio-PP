import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { Check, Sparkles } from 'lucide-react'
import { motion } from 'framer-motion'

const PLAN_FEATURES: Record<string, string[]> = {
  STARTER: [
    '1 portfolio',
    '30 AI tokens/month',
    '5,000 page views/month',
    'Subdomain hosting',
    'Basic form submissions',
  ],
  GROWTH: [
    '3 portfolios',
    '120 AI tokens/month',
    '50,000 page views/month',
    '1 custom domain',
    'CSV export of submissions',
    'Unlimited form storage',
  ],
  PRO: [
    '10 portfolios',
    '400 AI tokens/month',
    'Unlimited page views',
    'Unlimited custom domains',
    'Priority AI generation',
    'Priority support',
    'CSV export of submissions',
  ],
}

const PLAN_COLORS: Record<string, string> = {
  STARTER: 'from-slate-500 to-slate-600',
  GROWTH: 'from-purple-500 to-indigo-600',
  PRO: 'from-amber-500 to-orange-600',
}

export default function PlansPage() {
  const { data: plans } = useQuery({
    queryKey: ['plans'],
    queryFn: () => api.get('/billing/plans/').then((r) => r.data),
  })

  const { data: subscription } = useQuery({
    queryKey: ['subscription'],
    queryFn: () => api.get('/billing/subscription/').then((r) => r.data),
    retry: false,
  })

  const currentPlan = subscription?.plan?.code || 'STARTER'

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-3xl font-bold">Choose Your Plan</h1>
        <p className="text-muted-foreground mt-2">Scale your portfolio presence with the right plan.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto">
        {(plans || []).map((plan: any, i: number) => {
          const isCurrent = plan.code === currentPlan
          const isPopular = plan.code === 'GROWTH'

          return (
            <motion.div
              key={plan.code}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * i }}
              className={`glass rounded-2xl p-6 relative flex flex-col ${
                isPopular ? 'border-primary/30 ring-1 ring-primary/20' : ''
              }`}
            >
              {isPopular && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 rounded-full bg-gradient-to-r from-purple-500 to-indigo-600 text-white text-xs font-bold">
                  Most Popular
                </div>
              )}

              <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${PLAN_COLORS[plan.code]} flex items-center justify-center mb-4`}>
                <Sparkles className="w-6 h-6 text-white" />
              </div>

              <h3 className="text-xl font-bold">{plan.name}</h3>

              <div className="mt-2 mb-6">
                <span className="text-3xl font-bold">
                  {plan.price_monthly > 0 ? `₹${plan.price_monthly}` : 'Free'}
                </span>
                {plan.price_monthly > 0 && (
                  <span className="text-muted-foreground text-sm">/month</span>
                )}
              </div>

              <ul className="space-y-2.5 flex-1">
                {(PLAN_FEATURES[plan.code] || []).map((feature: string) => (
                  <li key={feature} className="flex items-start gap-2 text-sm">
                    <Check className="w-4 h-4 text-primary shrink-0 mt-0.5" />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>

              <button
                disabled={isCurrent}
                className={`mt-6 w-full py-2.5 rounded-lg text-sm font-medium transition-all ${
                  isCurrent
                    ? 'bg-accent text-muted-foreground cursor-default'
                    : isPopular
                    ? 'bg-gradient-to-r from-purple-500 to-indigo-600 text-white hover:from-purple-600 hover:to-indigo-700'
                    : 'bg-accent text-foreground hover:bg-accent/80'
                }`}
              >
                {isCurrent ? 'Current Plan' : plan.price_monthly > 0 ? 'Upgrade' : 'Downgrade'}
              </button>
            </motion.div>
          )
        })}
      </div>
    </div>
  )
}
