import React, { useEffect } from 'react'
import { CheckCircle2, AlertCircle, Info, AlertTriangle, X } from 'lucide-react'

export default function Toast({ type = 'info', message, onClose, duration = 4000 }) {
  useEffect(() => {
    if (!duration || !onClose) return
    const timer = setTimeout(() => {
      onClose()
    }, duration)
    return () => clearTimeout(timer)
  }, [duration, onClose])

  if (!message) return null

  const typeConfig = {
    success: {
      icon: CheckCircle2,
      bgColor: 'bg-emerald-950/80 border-emerald-500/40 text-emerald-300',
      iconColor: 'text-emerald-400',
    },
    error: {
      icon: AlertCircle,
      bgColor: 'bg-rose-950/80 border-rose-500/40 text-rose-300',
      iconColor: 'text-rose-400',
    },
    warning: {
      icon: AlertTriangle,
      bgColor: 'bg-amber-950/80 border-amber-500/40 text-amber-300',
      iconColor: 'text-amber-400',
    },
    info: {
      icon: Info,
      bgColor: 'bg-primary-950/80 border-primary-500/40 text-primary-300',
      iconColor: 'text-primary-400',
    },
  }

  const config = typeConfig[type] || typeConfig.info
  const IconComponent = config.icon

  return (
    <div
      className={`fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3 rounded-xl border backdrop-blur-md shadow-glass animate-slide-in-right max-w-md ${config.bgColor}`}
      role="alert"
    >
      <IconComponent className={`w-5 h-5 flex-shrink-0 ${config.iconColor}`} />
      <span className="text-sm font-medium text-slate-100 flex-1">{message}</span>
      {onClose && (
        <button
          onClick={onClose}
          className="text-slate-400 hover:text-white transition-colors p-1 rounded-lg hover:bg-white/10"
          aria-label="Close notification"
        >
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  )
}
