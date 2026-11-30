import React from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'

export default function StatCard({
  icon: Icon,
  label,
  value,
  trend,
  trendUp = true,
  color = 'primary',
  subtitle,
}) {
  const colorMap = {
    primary: {
      bg: 'bg-primary-500/10',
      text: 'text-primary-400',
      border: 'border-primary-500/20',
      glow: 'group-hover:border-primary-500/40 group-hover:shadow-[0_0_25px_rgba(99,102,241,0.2)]',
    },
    cyan: {
      bg: 'bg-accent-cyan/10',
      text: 'text-accent-cyan',
      border: 'border-accent-cyan/20',
      glow: 'group-hover:border-accent-cyan/40 group-hover:shadow-[0_0_25px_rgba(6,182,212,0.2)]',
    },
    emerald: {
      bg: 'bg-accent-emerald/10',
      text: 'text-accent-emerald',
      border: 'border-accent-emerald/20',
      glow: 'group-hover:border-accent-emerald/40 group-hover:shadow-[0_0_25px_rgba(16,185,129,0.2)]',
    },
    amber: {
      bg: 'bg-accent-amber/10',
      text: 'text-accent-amber',
      border: 'border-accent-amber/20',
      glow: 'group-hover:border-accent-amber/40 group-hover:shadow-[0_0_25px_rgba(245,158,11,0.2)]',
    },
    rose: {
      bg: 'bg-accent-rose/10',
      text: 'text-accent-rose',
      border: 'border-accent-rose/20',
      glow: 'group-hover:border-accent-rose/40 group-hover:shadow-[0_0_25px_rgba(244,63,94,0.2)]',
    },
  }

  const activeColor = colorMap[color] || colorMap.primary

  return (
    <div
      className={`group relative overflow-hidden rounded-2xl glass-card p-6 transition-all duration-300 ${activeColor.glow}`}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-slate-400 mb-1">{label}</p>
          <h3 className="text-3xl font-bold tracking-tight text-white mb-2">{value}</h3>
          
          {trend && (
            <div className="flex items-center gap-1.5 text-xs font-medium">
              {trendUp ? (
                <>
                  <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />
                  <span className="text-emerald-400">{trend}</span>
                </>
              ) : (
                <>
                  <TrendingDown className="w-3.5 h-3.5 text-rose-400" />
                  <span className="text-rose-400">{trend}</span>
                </>
              )}
              {subtitle && <span className="text-slate-500 ml-1">{subtitle}</span>}
            </div>
          )}
          {!trend && subtitle && (
            <p className="text-xs text-slate-500">{subtitle}</p>
          )}
        </div>

        {Icon && (
          <div className={`p-3 rounded-xl border ${activeColor.bg} ${activeColor.border} ${activeColor.text} group-hover:scale-110 transition-transform duration-200`}>
            <Icon className="w-6 h-6" />
          </div>
        )}
      </div>

      <div className="absolute -right-8 -bottom-8 w-24 h-24 rounded-full bg-primary-500/5 blur-xl group-hover:bg-primary-500/10 transition-colors pointer-events-none" />
    </div>
  )
}
