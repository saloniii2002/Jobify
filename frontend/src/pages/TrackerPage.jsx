import React, { useState, useEffect } from 'react'
import { CheckSquare, Clock, Building2, ExternalLink, Trash2, ChevronDown, Loader2, AlertCircle, Briefcase, MapPin, ArrowRight } from 'lucide-react'
import { savedJobsAPI } from '../services/api'
import { useNavigate } from 'react-router-dom'

const STATUS_CONFIG = {
  saved: { label: 'Saved', color: 'text-slate-300', bg: 'bg-slate-500/10 border-slate-500/20' },
  applied: { label: 'Applied', color: 'text-accent-cyan', bg: 'bg-accent-cyan/10 border-accent-cyan/20' },
  assessment: { label: 'Assessment', color: 'text-blue-300', bg: 'bg-blue-500/10 border-blue-500/20' },
  interview: { label: 'Interviewing', color: 'text-accent-amber', bg: 'bg-accent-amber/10 border-accent-amber/20' },
  offered: { label: 'Offered', color: 'text-accent-emerald', bg: 'bg-accent-emerald/10 border-accent-emerald/20' },
  rejected: { label: 'Rejected', color: 'text-red-300', bg: 'bg-red-500/10 border-red-500/20' },
  withdrawn: { label: 'Withdrawn', color: 'text-slate-500', bg: 'bg-slate-800/50 border-slate-700/30' },
}

const COLUMNS = [
  { key: 'saved', label: 'Saved Jobs', statuses: ['saved'] },
  { key: 'applied', label: 'Applied', statuses: ['applied', 'assessment'] },
  { key: 'interview', label: 'Interviewing', statuses: ['interview'] },
  { key: 'offered', label: 'Offered / Closed', statuses: ['offered', 'rejected', 'withdrawn'] },
]

const NEXT_STATUSES = {
  saved: ['applied'],
  applied: ['assessment', 'interview', 'withdrawn'],
  assessment: ['interview', 'withdrawn'],
  interview: ['offered', 'rejected', 'withdrawn'],
  offered: ['withdrawn'],
  rejected: [],
  withdrawn: [],
}

export default function TrackerPage() {
  const [savedJobs, setSavedJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [updatingId, setUpdatingId] = useState(null)
  const [deletingId, setDeletingId] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    loadSavedJobs()
  }, [])

  const loadSavedJobs = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await savedJobsAPI.list()
      setSavedJobs(data || [])
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load saved jobs.')
    } finally {
      setLoading(false)
    }
  }

  const handleStatusUpdate = async (savedId, newStatus) => {
    setUpdatingId(savedId)
    try {
      const updated = await savedJobsAPI.updateStatus(savedId, newStatus)
      setSavedJobs(prev => prev.map(j => j.id === savedId ? updated : j))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update status.')
    } finally {
      setUpdatingId(null)
    }
  }

  const handleDelete = async (savedId) => {
    if (!window.confirm('Remove this job from your tracker?')) return
    setDeletingId(savedId)
    try {
      await savedJobsAPI.remove(savedId)
      setSavedJobs(prev => prev.filter(j => j.id !== savedId))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to remove job.')
    } finally {
      setDeletingId(null)
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 animate-fade-in">
        <Loader2 className="w-8 h-8 text-accent-violet animate-spin" />
        <span className="text-sm text-slate-400">Loading your tracker…</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 animate-fade-in">
        <AlertCircle className="w-8 h-8 text-red-400" />
        <p className="text-sm text-red-300">{error}</p>
        <button onClick={loadSavedJobs} className="mt-2 px-4 py-2 rounded-xl bg-primary-600 hover:bg-primary-500 text-white text-sm font-semibold transition-colors">
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Application Tracker
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Track saved jobs, applications, interview stages, and outcomes.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-xs text-slate-500">{savedJobs.length} tracked job{savedJobs.length !== 1 ? 's' : ''}</span>
        </div>
      </div>

      {savedJobs.length === 0 ? (
        <div className="glass-card rounded-2xl p-12 border border-white/5 text-center space-y-4">
          <CheckSquare className="w-14 h-14 text-slate-600 mx-auto" />
          <h3 className="text-lg font-bold text-white">No tracked jobs yet</h3>
          <p className="text-sm text-slate-400 max-w-md mx-auto">
            Start by saving jobs from the Job Discovery page. Saved jobs appear here so you can track your application progress.
          </p>
          <button
            onClick={() => navigate('/jobs')}
            className="mt-2 px-6 py-2.5 rounded-xl bg-primary-600 hover:bg-primary-500 text-white text-sm font-semibold transition-colors inline-flex items-center gap-2"
          >
            <Briefcase className="w-4 h-4" />
            Browse Jobs
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          {COLUMNS.map(col => {
            const colJobs = savedJobs.filter(j => col.statuses.includes(j.status))
            return (
              <div key={col.key} className="glass-card rounded-2xl p-4 border border-white/5 space-y-3 min-h-[200px]">
                <div className="flex items-center justify-between pb-2 border-b border-white/5">
                  <span className={`text-sm font-bold ${STATUS_CONFIG[col.statuses[0]]?.color || 'text-slate-300'}`}>{col.label}</span>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-surface-900 border border-white/10 text-slate-300">
                    {colJobs.length}
                  </span>
                </div>

                {colJobs.length === 0 ? (
                  <p className="text-xs text-slate-600 text-center py-4">No jobs here</p>
                ) : (
                  <div className="space-y-2">
                    {colJobs.map(job => {
                      const cfg = STATUS_CONFIG[job.status] || STATUS_CONFIG.saved
                      const nextStatuses = NEXT_STATUSES[job.status] || []
                      const isUpdating = updatingId === job.id
                      const isDeleting = deletingId === job.id

                      return (
                        <div key={job.id} className="p-3 rounded-xl bg-surface-900/60 border border-white/5 space-y-2 hover:border-white/10 transition-colors">
                          <div className="flex items-start justify-between gap-2">
                            <div className="min-w-0">
                              <h4 className="text-xs font-bold text-white truncate">{job.job_title || 'Untitled Job'}</h4>
                              {job.company && (
                                <span className="text-[10px] text-slate-400 flex items-center gap-1 mt-0.5">
                                  <Building2 className="w-3 h-3" /> {job.company}
                                </span>
                              )}
                              {job.location && (
                                <span className="text-[10px] text-slate-500 flex items-center gap-1">
                                  <MapPin className="w-3 h-3" /> {job.location}
                                </span>
                              )}
                            </div>
                            <span className={`text-[9px] px-1.5 py-0.5 rounded-full border font-semibold flex-shrink-0 ${cfg.bg} ${cfg.color}`}>
                              {cfg.label}
                            </span>
                          </div>

                          {job.match_score != null && (
                            <div className="text-[10px] text-accent-emerald font-semibold">
                              {job.match_score}% match
                            </div>
                          )}

                          {job.notes && (
                            <p className="text-[10px] text-slate-500 line-clamp-2">{job.notes}</p>
                          )}

                          <div className="flex items-center gap-1 pt-1 border-t border-white/5 flex-wrap">
                            {nextStatuses.map(ns => (
                              <button
                                key={ns}
                                onClick={() => handleStatusUpdate(job.id, ns)}
                                disabled={isUpdating}
                                className="text-[10px] px-2 py-1 rounded-lg bg-surface-900 hover:bg-surface-800 border border-white/10 text-slate-300 transition-colors flex items-center gap-0.5"
                              >
                                <ArrowRight className="w-2.5 h-2.5" />
                                {STATUS_CONFIG[ns]?.label || ns}
                              </button>
                            ))}
                            <button
                              onClick={() => handleDelete(job.id)}
                              disabled={isDeleting}
                              className="text-[10px] px-2 py-1 rounded-lg hover:bg-red-500/10 text-red-400 hover:text-red-300 transition-colors ml-auto"
                              title="Remove from tracker"
                            >
                              <Trash2 className="w-3 h-3" />
                            </button>
                            {job.application_url && (
                              <a
                                href={job.application_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-[10px] px-2 py-1 rounded-lg hover:bg-primary-600/10 text-primary-400 hover:text-primary-300 transition-colors"
                                title="Open job listing"
                              >
                                <ExternalLink className="w-3 h-3" />
                              </a>
                            )}
                          </div>
                        </div>
                      )
                    })}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
