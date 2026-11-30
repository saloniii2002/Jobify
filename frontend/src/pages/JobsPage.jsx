import React, { useState, useEffect, useMemo } from 'react'
import { Briefcase, Search, Filter, Globe, ExternalLink, Sparkles, Building2, MapPin, Bookmark, BookmarkCheck, ChevronLeft, ChevronRight, Loader2, AlertCircle } from 'lucide-react'
import { jobsAPI, matchAPI, savedJobsAPI } from '../services/api'

export default function JobsPage() {
  const [jobs, setJobs] = useState([])
  const [matchMap, setMatchMap] = useState({})
  const [savedJobIds, setSavedJobIds] = useState(new Set())
  const [savingId, setSavingId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [jobType, setJobType] = useState('all')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const pageSize = 20

  useEffect(() => {
    loadData()
  }, [page])

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [jobsRes, savedRes] = await Promise.all([
        jobsAPI.list(page, pageSize),
        savedJobsAPI.list().catch(() => []),
      ])
      setJobs(jobsRes.items || [])
      setTotal(jobsRes.total || 0)

      const savedIds = new Set((savedRes || []).map(s => s.job_id))
      setSavedJobIds(savedIds)

      // Try loading match data (may fail if no resume uploaded yet)
      try {
        const matchRes = await matchAPI.getMatches(1, 100)
        const map = {}
        for (const m of (matchRes.items || [])) {
          map[m.job_id] = m
        }
        setMatchMap(map)
      } catch {
        // No matches available — that's fine
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load jobs.')
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async (jobId) => {
    setSavingId(jobId)
    try {
      if (savedJobIds.has(jobId)) {
        // Find the saved job entry and remove it
        const savedList = await savedJobsAPI.list()
        const entry = savedList.find(s => s.job_id === jobId)
        if (entry) {
          await savedJobsAPI.remove(entry.id)
          setSavedJobIds(prev => { const n = new Set(prev); n.delete(jobId); return n })
        }
      } else {
        await savedJobsAPI.save(jobId)
        setSavedJobIds(prev => new Set(prev).add(jobId))
      }
    } catch (err) {
      // Silently handle 409 (already saved)
      if (err.response?.status === 409) {
        setSavedJobIds(prev => new Set(prev).add(jobId))
      }
    } finally {
      setSavingId(null)
    }
  }

  const filtered = useMemo(() => {
    let result = jobs
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase()
      result = result.filter(j =>
        (j.title || '').toLowerCase().includes(q) ||
        (j.company || '').toLowerCase().includes(q) ||
        (j.location || '').toLowerCase().includes(q)
      )
    }
    if (jobType !== 'all') {
      result = result.filter(j => j.job_type === jobType)
    }
    return result
  }, [jobs, searchQuery, jobType])

  const totalPages = Math.ceil(total / pageSize)

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 animate-fade-in">
        <Loader2 className="w-8 h-8 text-accent-cyan animate-spin" />
        <span className="text-sm text-slate-400">Loading jobs…</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 animate-fade-in">
        <AlertCircle className="w-8 h-8 text-red-400" />
        <p className="text-sm text-red-300">{error}</p>
        <button onClick={loadData} className="mt-2 px-4 py-2 rounded-xl bg-primary-600 hover:bg-primary-500 text-white text-sm font-semibold transition-colors">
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
            Job Discovery
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            {total} job{total !== 1 ? 's' : ''} from external feeds — matched against your resume skills.
          </p>
        </div>
      </div>

      {/* Search & Filter Bar */}
      <div className="glass-card rounded-2xl p-4 border border-white/5 flex flex-col md:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            placeholder="Search by job title, company, or location..."
            className="w-full pl-10 pr-4 py-2 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-accent-cyan"
          />
        </div>
        <div className="flex gap-2">
          <select
            value={jobType}
            onChange={e => setJobType(e.target.value)}
            className="px-3 py-2 bg-surface-900/80 border border-white/10 rounded-xl text-xs text-slate-300 focus:outline-none"
          >
            <option value="all">All Job Types</option>
            <option value="full-time">Full-Time</option>
            <option value="remote">Remote</option>
            <option value="internship">Internship</option>
            <option value="part-time">Part-Time</option>
            <option value="contract">Contract</option>
          </select>
        </div>
      </div>

      {/* Source Banner */}
      <div className="p-4 rounded-xl bg-surface-900/40 border border-white/5 flex items-center gap-3 text-xs text-slate-400">
        <Globe className="w-4 h-4 text-accent-cyan flex-shrink-0" />
        <span>
          Jobs are synced from external APIs. Candidates apply directly on employer source links.
        </span>
      </div>

      {/* Empty state */}
      {jobs.length === 0 && (
        <div className="glass-card rounded-2xl p-12 border border-white/5 text-center space-y-3">
          <Briefcase className="w-12 h-12 text-slate-600 mx-auto" />
          <h3 className="text-lg font-bold text-white">No jobs loaded yet</h3>
          <p className="text-sm text-slate-400 max-w-md mx-auto">
            Jobs are synced from external APIs (Adzuna, Remotive). An admin can trigger a sync via POST /api/v1/jobs/sync.
          </p>
        </div>
      )}

      {/* Job Cards */}
      <div className="grid grid-cols-1 gap-4">
        {filtered.map(job => {
          const match = matchMap[job.id]
          const isSaved = savedJobIds.has(job.id)
          const skills = Array.isArray(job.required_skills) ? job.required_skills : []

          return (
            <div
              key={job.id}
              className="glass-card rounded-2xl p-6 border border-white/5 hover:border-accent-cyan/30 transition-all space-y-4"
            >
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <h3 className="text-base font-bold text-white">{job.title}</h3>
                    {job.job_type && (
                      <span className="text-[10px] px-2 py-0.5 rounded-full bg-accent-cyan/10 text-accent-cyan font-medium border border-accent-cyan/20">
                        {job.job_type}
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-slate-400 flex-wrap">
                    {job.company && (
                      <span className="flex items-center gap-1">
                        <Building2 className="w-3.5 h-3.5" />
                        {job.company}
                      </span>
                    )}
                    {job.location && (
                      <span className="flex items-center gap-1">
                        <MapPin className="w-3.5 h-3.5" />
                        {job.location}
                      </span>
                    )}
                    {job.salary_range && <span>{job.salary_range}</span>}
                  </div>
                </div>

                {match && (
                  <span className="px-3 py-1 rounded-full bg-accent-emerald/10 text-accent-emerald font-bold text-xs border border-accent-emerald/20 flex items-center gap-1 self-start">
                    <Sparkles className="w-3.5 h-3.5" />
                    {match.match_score}% Match
                  </span>
                )}
              </div>

              {skills.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {skills.slice(0, 10).map((s, si) => {
                    const isMatched = match?.matched_skills?.map(ms => ms.toLowerCase()).includes(s.toLowerCase())
                    return (
                      <span
                        key={si}
                        className={`text-xs px-2.5 py-1 rounded-lg border ${isMatched ? 'bg-accent-emerald/10 border-accent-emerald/20 text-accent-emerald' : 'bg-surface-900 border-white/5 text-slate-300'}`}
                      >
                        {s}
                      </span>
                    )
                  })}
                </div>
              )}

              {match?.missing_skills?.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  <span className="text-[10px] text-slate-500 self-center mr-1">Missing:</span>
                  {match.missing_skills.slice(0, 5).map((s, si) => (
                    <span key={si} className="text-xs px-2 py-0.5 rounded-lg bg-red-500/10 border border-red-500/20 text-red-300">
                      {s}
                    </span>
                  ))}
                </div>
              )}

              <div className="flex items-center justify-between pt-2 border-t border-white/5 text-xs">
                <span className="text-slate-500">
                  {job.posted_date ? `Posted ${job.posted_date}` : 'Recently posted'}
                </span>
                <div className="flex gap-2">
                  <button
                    onClick={() => handleSave(job.id)}
                    disabled={savingId === job.id}
                    className={`px-3 py-1.5 rounded-lg border transition-colors flex items-center gap-1 ${
                      isSaved
                        ? 'bg-accent-amber/10 border-accent-amber/30 text-accent-amber'
                        : 'bg-surface-900 hover:bg-surface-800 text-slate-300 border-white/10'
                    }`}
                  >
                    {isSaved ? <BookmarkCheck className="w-3.5 h-3.5" /> : <Bookmark className="w-3.5 h-3.5" />}
                    {isSaved ? 'Saved' : 'Save'}
                  </button>
                  {job.application_url && (
                    <a
                      href={job.application_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-4 py-1.5 rounded-lg bg-primary-600 hover:bg-primary-500 text-white font-medium flex items-center gap-1 transition-colors"
                    >
                      <span>Apply</span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-4 pt-4">
          <button
            onClick={() => setPage(p => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-3 py-2 rounded-xl bg-surface-900 border border-white/10 text-sm text-slate-300 disabled:opacity-30 hover:bg-surface-800 transition-colors flex items-center gap-1"
          >
            <ChevronLeft className="w-4 h-4" /> Prev
          </button>
          <span className="text-sm text-slate-400">Page {page} of {totalPages}</span>
          <button
            onClick={() => setPage(p => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="px-3 py-2 rounded-xl bg-surface-900 border border-white/10 text-sm text-slate-300 disabled:opacity-30 hover:bg-surface-800 transition-colors flex items-center gap-1"
          >
            Next <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  )
}
