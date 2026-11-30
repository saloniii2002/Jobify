import React from 'react'

export default function LoadingSpinner({ size = 'md', label = '', fullScreen = false }) {
  const sizeMap = {
    sm: 'w-5 h-5 border-2',
    md: 'w-8 h-8 border-3',
    lg: 'w-12 h-12 border-4',
    xl: 'w-16 h-16 border-4',
  }

  const spinner = (
    <div className="flex flex-col items-center justify-center gap-3">
      <div
        className={`${sizeMap[size] || sizeMap.md} rounded-full border-slate-700/60 border-t-primary-500 border-r-accent-violet animate-spin shadow-glow-sm`}
        role="status"
        aria-label="Loading"
      />
      {label && <p className="text-sm text-slate-400 font-medium tracking-wide animate-pulse">{label}</p>}
    </div>
  )

  if (fullScreen) {
    return (
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/80 backdrop-blur-md">
        {spinner}
      </div>
    )
  }

  return spinner
}
