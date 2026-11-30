import React, { useState, useEffect } from 'react'
import { Compass, CheckCircle2, XCircle, ArrowUpRight, BookOpen, Layers, Target, Loader2, AlertCircle, Search, RotateCcw } from 'lucide-react'
import { skillGapAPI } from '../services/api'

export default function SkillGapPage() {
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState(null)
  const [targetRole, setTargetRole] = useState('')
  const [showForm, setShowForm] = useState(false)

  useEffect(() => {
    loadExisting()
  }, [])

  const loadExisting = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await skillGapAPI.get()
      setAnalysis(data)
      setTargetRole(data.target_role || '')
      setShowForm(false)
    } catch (err) {
      if (err.response?.status === 404) {
        setShowForm(true)
      } else {
        setError(err.response?.data?.detail || 'Failed to load analysis.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyze = async (e) => {
    e.preventDefault()
    if (!targetRole.trim()) return
    setAnalyzing(true)
    setError(null)
    try {
      const data = await skillGapAPI.analyze(targetRole.trim())
      setAnalysis(data)
      setShowForm(false)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Make sure you have an uploaded resume.')
    } finally {
      setAnalyzing(false)
    }
  }

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'bg-red-500/10 border-red-500/20 text-red-300'
      case 'medium': return 'bg-accent-amber/10 border-accent-amber/20 text-accent-amber'
      case 'low': return 'bg-slate-500/10 border-slate-500/20 text-slate-400'
      default: return 'bg-slate-500/10 border-slate-500/20 text-slate-400'
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 animate-fade-in">
        <Loader2 className="w-8 h-8 text-accent-emerald animate-spin" />
        <span className="text-sm text-slate-400">Loading skill analysis…</span>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Skill Gap & Learning Roadmap
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Compare your resume skills against target role demands and follow a step-by-step learning path.
          </p>
        </div>
        {analysis && !showForm && (
          <button
            onClick={() => setShowForm(true)}
            className="self-start px-4 py-2 rounded-xl bg-accent-emerald/10 hover:bg-accent-emerald/20 border border-accent-emerald/30 text-accent-emerald text-xs font-semibold transition-colors flex items-center gap-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Re-analyze
          </button>
        )}
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 flex items-center gap-3 text-sm text-red-300">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* Analyze Form */}
      {(showForm || !analysis) && (
        <div className="glass-card rounded-2xl p-8 border border-white/5 text-center space-y-6">
          <Compass className="w-14 h-14 text-accent-emerald mx-auto" />
          <div>
            <h2 className="text-xl font-bold text-white">Analyze Your Skill Gap</h2>
            <p className="text-sm text-slate-400 mt-2 max-w-lg mx-auto">
              Enter your target role to compare your resume skills against industry requirements. AI will generate a personalized learning roadmap.
            </p>
          </div>
          <form onSubmit={handleAnalyze} className="flex flex-col sm:flex-row gap-3 max-w-lg mx-auto">
            <input
              type="text"
              value={targetRole}
              onChange={e => setTargetRole(e.target.value)}
              placeholder="e.g. Full-Stack Engineer, ML Engineer, DevOps..."
              className="flex-1 px-4 py-3 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-accent-emerald"
              required
            />
            <button
              type="submit"
              disabled={analyzing || !targetRole.trim()}
              className="px-6 py-3 rounded-xl bg-primary-600 hover:bg-primary-500 text-white font-semibold text-sm transition-colors disabled:opacity-50 flex items-center gap-2 justify-center"
            >
              {analyzing ? <Loader2 className="w-4 h-4 animate-spin" /> : <Target className="w-4 h-4" />}
              {analyzing ? 'Analyzing…' : 'Analyze'}
            </button>
          </form>
        </div>
      )}

      {/* Results */}
      {analysis && !showForm && (
        <>
          {/* Readiness Card */}
          <div className="glass-card rounded-2xl p-6 border border-white/5 flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <span className="text-xs uppercase font-semibold text-primary-400 tracking-wider">
                Target Analysis
              </span>
              <h2 className="text-xl font-bold text-white mt-1">{analysis.target_role}</h2>
              <p className="text-xs text-slate-400 mt-1 max-w-xl">
                Based on role requirements, you possess {analysis.readiness_pct}% of the demanded core skills.
                {analysis.priority_skills?.length > 0 && (
                  <> Focus on <strong className="text-accent-amber">{analysis.priority_skills.slice(0, 2).join(' and ')}</strong> to improve your match rate.</>
                )}
              </p>
            </div>
            <div className="flex items-center gap-6">
              <div className="text-center">
                <span className={`text-3xl font-extrabold block ${analysis.readiness_pct >= 70 ? 'text-accent-emerald' : analysis.readiness_pct >= 40 ? 'text-accent-amber' : 'text-red-400'}`}>
                  {analysis.readiness_pct}%
                </span>
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Readiness</span>
              </div>
              <div className="text-center">
                <span className="text-3xl font-extrabold text-accent-amber block">{analysis.missing_skills?.length || 0}</span>
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Gaps</span>
              </div>
              <div className="text-center">
                <span className="text-3xl font-extrabold text-accent-emerald block">{analysis.matched_skills?.length || 0}</span>
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Matched</span>
              </div>
            </div>
          </div>

          {/* Skills Matrix */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Matched Skills */}
            <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-accent-emerald" />
                Skills You Have
              </h3>
              <div className="flex flex-wrap gap-2">
                {(analysis.matched_skills || []).length === 0 ? (
                  <p className="text-sm text-slate-500">No matching skills detected.</p>
                ) : (
                  analysis.matched_skills.map((skill, i) => (
                    <span key={i} className="text-xs px-3 py-1.5 rounded-lg bg-accent-emerald/10 border border-accent-emerald/20 text-accent-emerald font-medium">
                      {skill}
                    </span>
                  ))
                )}
              </div>
            </div>

            {/* Missing Skills */}
            <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <XCircle className="w-5 h-5 text-red-400" />
                Skills to Learn
              </h3>
              <div className="flex flex-wrap gap-2">
                {(analysis.missing_skills || []).length === 0 ? (
                  <p className="text-sm text-accent-emerald">🎉 You have all required skills!</p>
                ) : (
                  analysis.missing_skills.map((skill, i) => (
                    <span key={i} className="text-xs px-3 py-1.5 rounded-lg bg-red-500/10 border border-red-500/20 text-red-300 font-medium">
                      {skill}
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Priority Skills */}
          {analysis.priority_skills?.length > 0 && (
            <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Layers className="w-5 h-5 text-accent-amber" />
                Priority Skills — Focus on These First
              </h3>
              <div className="flex flex-wrap gap-2">
                {analysis.priority_skills.map((skill, i) => (
                  <span key={i} className="text-sm px-4 py-2 rounded-xl bg-accent-amber/10 border border-accent-amber/20 text-accent-amber font-semibold">
                    #{i + 1} {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Learning Roadmap */}
          {analysis.learning_roadmap?.length > 0 && (
            <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-5">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <BookOpen className="w-5 h-5 text-primary-400" />
                Learning Roadmap
              </h3>
              <div className="space-y-4">
                {analysis.learning_roadmap.map((item, i) => (
                  <div key={i} className="p-4 rounded-xl bg-surface-900/60 border border-white/5 space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="text-sm font-bold text-white flex items-center gap-2">
                        <span className="text-xs text-slate-500 font-mono w-6">#{i + 1}</span>
                        {item.skill}
                      </h4>
                      <span className={`text-[10px] px-2.5 py-0.5 rounded-full border font-semibold uppercase tracking-wider ${getPriorityColor(item.priority)}`}>
                        {item.priority}
                      </span>
                    </div>
                    {item.resources?.length > 0 && (
                      <div className="flex flex-wrap gap-2 pl-8">
                        {item.resources.map((url, ri) => (
                          <a
                            key={ri}
                            href={url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-xs text-primary-400 hover:text-primary-300 flex items-center gap-1 underline underline-offset-2"
                          >
                            <ArrowUpRight className="w-3 h-3" />
                            Resource {ri + 1}
                          </a>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
