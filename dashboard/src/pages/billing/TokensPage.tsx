import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { Coins, ShoppingCart, Loader2 } from 'lucide-react'
import { motion } from 'framer-motion'

const TOKEN_BUNDLES = [
  { amount: 100, price: 499, popular: false },
  { amount: 500, price: 1999, popular: true },
  { amount: 2000, price: 5999, popular: false },
]

export default function TokensPage() {
  const queryClient = useQueryClient()

  const { data: wallet } = useQuery({
    queryKey: ['wallet'],
    queryFn: () => api.get('/billing/wallet/').then((r) => r.data),
  })

  const { data: transactions } = useQuery({
    queryKey: ['transactions'],
    queryFn: () => api.get('/billing/transactions/').then((r) => r.data.results || r.data),
  })

  const buyMutation = useMutation({
    mutationFn: (bundle: number) =>
      api.post('/billing/checkout/tokens/', { bundle }).then((r) => r.data),
    onSuccess: (data) => {
      // In production, this would open Razorpay Checkout
      alert(`Razorpay Order created: ${data.razorpay_order_id}\nAmount: ₹${data.amount}\n\nIn production, this opens Razorpay Checkout.`)
    },
  })

  return (
    <div className="space-y-8 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold">AI Tokens</h1>
        <p className="text-muted-foreground">Purchase tokens to power AI portfolio generation.</p>
      </div>

      {/* Current Balance */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass rounded-2xl p-8 flex items-center gap-6"
      >
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-amber-400 to-orange-500 flex items-center justify-center">
          <Coins className="w-8 h-8 text-white" />
        </div>
        <div>
          <p className="text-sm text-muted-foreground">Current Balance</p>
          <p className="text-4xl font-bold">{wallet?.balance ?? 0} <span className="text-lg text-muted-foreground">tokens</span></p>
          <p className="text-xs text-muted-foreground mt-1">
            Lifetime: {wallet?.lifetime_purchased ?? 0} purchased · {wallet?.lifetime_consumed ?? 0} used
          </p>
        </div>
      </motion.div>

      {/* Token Bundles */}
      <div>
        <h2 className="text-lg font-semibold mb-4">Buy Token Bundles</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {TOKEN_BUNDLES.map((bundle, i) => (
            <motion.div
              key={bundle.amount}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * i }}
              className={`glass rounded-xl p-5 relative ${bundle.popular ? 'border-primary/30 ring-1 ring-primary/20' : ''}`}
            >
              {bundle.popular && (
                <div className="absolute -top-2.5 right-4 px-2 py-0.5 rounded-full bg-primary text-white text-xs font-bold">
                  Best Value
                </div>
              )}
              <p className="text-3xl font-bold">{bundle.amount}</p>
              <p className="text-sm text-muted-foreground">tokens</p>
              <p className="text-xl font-semibold mt-3">₹{bundle.price}</p>
              <p className="text-xs text-muted-foreground">₹{(bundle.price / bundle.amount).toFixed(1)}/token</p>
              <button
                onClick={() => buyMutation.mutate(bundle.amount)}
                disabled={buyMutation.isPending}
                className="mt-4 w-full py-2 rounded-lg bg-accent hover:bg-accent/80 text-sm font-medium transition-colors flex items-center justify-center gap-2"
              >
                {buyMutation.isPending ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ShoppingCart className="w-3.5 h-3.5" />}
                Buy
              </button>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Transaction History */}
      <div>
        <h2 className="text-lg font-semibold mb-4">Transaction History</h2>
        <div className="glass rounded-xl overflow-hidden">
          {transactions?.length ? (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left px-4 py-3 font-medium text-muted-foreground">Type</th>
                  <th className="text-right px-4 py-3 font-medium text-muted-foreground">Amount</th>
                  <th className="text-right px-4 py-3 font-medium text-muted-foreground">Balance</th>
                  <th className="text-right px-4 py-3 font-medium text-muted-foreground">Date</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((tx: any) => (
                  <tr key={tx.id} className="border-b border-border/50 last:border-0">
                    <td className="px-4 py-3 capitalize">{tx.type.replace('_', ' ')}</td>
                    <td className={`px-4 py-3 text-right font-medium ${tx.amount > 0 ? 'text-emerald-400' : 'text-destructive'}`}>
                      {tx.amount > 0 ? '+' : ''}{tx.amount}
                    </td>
                    <td className="px-4 py-3 text-right">{tx.balance_after}</td>
                    <td className="px-4 py-3 text-right text-muted-foreground">
                      {new Date(tx.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="p-8 text-center text-muted-foreground">No transactions yet.</div>
          )}
        </div>
      </div>
    </div>
  )
}
