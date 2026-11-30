import React from 'react'
import { Link } from 'react-router-dom'
import { Home, ArrowLeft } from 'lucide-react'

export default function NotFoundPage() {
  return (
    <div className="min-h-screen bg-surface-950 text-slate-100 flex flex-col items-center justify-center p-6 text-center">
      <div className="glass-card rounded-3xl p-10 max-w-md border border-white/10 shadow-2xl space-y-4">
        <span className="text-6xl font-black gradient-text">404</span>
        <h1 className="text-xl font-bold text-white">Page Not Found</h1>
        <p className="text-sm text-slate-400">
          The requested page doesn't exist or has moved. Return to the candidate dashboard to continue.
        </p>
        <div className="pt-2">
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-primary-600 hover:bg-primary-500 text-white font-semibold text-xs transition-colors"
          >
            <Home className="w-4 h-4" />
            <span>Go to Dashboard</span>
          </Link>
        </div>
      </div>
    </div>
  )
}
