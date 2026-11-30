import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  FileText,
  Briefcase,
  Sparkles,
  Compass,
  ArrowRight,
  TrendingUp,
  Clock,
  CheckCircle2,
  AlertTriangle,
  UploadCloud,
  ChevronRight,
  Target,
  BookmarkCheck,
  Building2,
  MapPin,
  ExternalLink,
  Loader2,
} from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import StatCard from '../components/ui/StatCard'
import {
  resumeAPI,
  jobsAPI,
  matchAPI,
  skillGapAPI,
  savedJobsAPI,
  interviewAPI,
  profileAPI,
} from '../services/api'

export default function DashboardPage() {
  const user = useAuthStore((state) => state.user)
  const firstName = user?.full_name ? user.full_name.split(' ')[0] : 'Candidate'

  const [loading, setLoading] = useState(true)
  const [resumes, setResumes] = useState([])
  const [activeResume, setActiveResume] = useState(null)
  const [jobMatches, setJobMatches] = useState([])
  const [totalJobs, setTotalJobs] = useState(0)
  const [skillGap, setSkillGap] = useState(null)
  const [savedJobs, setSavedJobs] = useState([])
  const [interviewStats, setInterviewStats] = useState(null)
  const [profile, setProfile] = useState(null)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    setLoading(true)
    try {
      const [resumesData, jobsData, matchesData, gapData, savedData, intStatsData, profData] =
        await Promise.allSettled([
          resumeAPI.list(),
          jobsAPI.list(1, 5),
          matchAPI.getMatches(1, 5),
          skillGapAPI.get(),
          savedJobsAPI.list(),
          interviewAPI.getStats(),
          profileAPI.get(),
        ])

      if (resumesData.status === 'fulfilled' && resumesData.value?.items) {
        setResumes(resumesData.value.items)
        const active = resumesData.value.items.find((r) => r.is_active) || resumesData.value.items[0]
        setActiveResume(active)
      }
      if (jobsData.status === 'fulfilled') {
        setTotalJobs(jobsData.value?.total || 0)
      }
      if (matchesData.status === 'fulfilled' && matchesData.value?.items) {
        setJobMatches(matchesData.value.items)
      }
      if (gapData.status === 'fulfilled') {
        setSkillGap(gapData.value)
      }
      if (savedData.status === 'fulfilled') {
        setSavedJobs(savedData.value || [])
      }
      if (intStatsData.status === 'fulfilled') {
        setInterviewStats(intStatsData.value)
      }
      if (profData.status === 'fulfilled') {
        setProfile(profData.value)
      }
    } catch (err) {
      console.error('Error fetching dashboard data:', err)
    } finally {
      setLoading(false)
    }
  }

  // Calculate profile completion
  const calculateProfileCompletion = () => {
    if (!profile) return 20
    let score = 20 // account exists
    if (profile.target_role) score += 20
    if (profile.skills_summary) score += 20
    if (profile.preferred_location) score += 20
    if (resumes.length > 0) score += 20
    return score
  }

  const profilePct = calculateProfileCompletion()
  const topMatch = jobMatches.length > 0 ? jobMatches[0] : null

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome Hero Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-primary-950/80 via-surface-900 to-surface-950 p-8 sm:p-10 border border-primary-500/20 shadow-glass">
        <div className="absolute top-0 right-0 w-96 h-96 bg-primary-600/10 blur-3xl rounded-full pointer-events-none" />
        <div className="relative z-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary-500/10 border border-primary-500/20 text-xs font-semibold text-primary-300 mb-4">
            <Sparkles className="w-3.5 h-3.5 text-primary-400" />
            <span>AI Career Intelligence Hub</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight leading-tight">
            Welcome back, <span className="gradient-text">{firstName}</span>! 👋
          </h1>
          <p className="mt-2 text-base text-slate-300 leading-relaxed">
            {activeResume
              ? `Your active resume (${activeResume.file_name}) is synced with AI matching, skill roadmaps, and mock interview studio.`
              : 'Upload your resume to unlock semantic job matching, gap analysis, and practice role-specific technical interviews with Generative AI.'}
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/resume"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-primary-600 to-accent-violet hover:from-primary-500 hover:to-accent-violet text-white text-sm font-semibold shadow-glow-sm hover:shadow-glow transition-all"
            >
              <UploadCloud className="w-4 h-4" />
              <span>{resumes.length > 0 ? 'Manage Resumes' : 'Upload Resume'}</span>
            </Link>
            <Link
              to="/interview-prep"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-surface-900/90 hover:bg-surface-800 border border-primary-500/30 text-primary-300 text-sm font-semibold transition-all hover:border-primary-500/60"
            >
              <Sparkles className="w-4 h-4 text-accent-cyan" />
              <span>Open GenAI Interview Studio</span>
            </Link>
          </div>
        </div>
      </div>

      {/* Top Metric Cards — Real Database Values */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          icon={FileText}
          label="Resumes Uploaded"
          value={loading ? '...' : resumes.length.toString()}
          trend={activeResume ? 'Active profile ready' : 'No active resume'}
          trendUp={resumes.length > 0}
          color="primary"
          subtitle={activeResume ? `Active: ${activeResume.file_name}` : 'Upload your first resume'}
        />
        <StatCard
          icon={Briefcase}
          label="Live Jobs Available"
          value={loading ? '...' : totalJobs.toString()}
          trend={topMatch ? `Top match: ${topMatch.match_score}%` : 'Synced from API'}
          trendUp={totalJobs > 0}
          color="cyan"
          subtitle={topMatch ? topMatch.title : 'External job listings'}
        />
        <StatCard
          icon={Compass}
          label="Target Readiness"
          value={loading ? '...' : skillGap ? `${skillGap.readiness_pct}%` : 'N/A'}
          trend={skillGap ? `${skillGap.missing_skills?.length || 0} gaps detected` : 'Analysis pending'}
          trendUp={skillGap ? skillGap.readiness_pct >= 60 : false}
          color="emerald"
          subtitle={skillGap ? `Role: ${skillGap.target_role}` : 'Set target role in Skill Gap'}
        />
        <StatCard
          icon={Sparkles}
          label="Mock Interviews"
          value={loading ? '...' : (interviewStats?.total_completed || 0).toString()}
          trend={interviewStats?.avg_overall_score ? `Avg: ${interviewStats.avg_overall_score}/100` : 'Ready to start'}
          trendUp={(interviewStats?.total_completed || 0) > 0}
          color="amber"
          subtitle="Adaptive GenAI feedback"
        />
      </div>

      {/* Main Grid: Quick Actions & Recent Matches */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column (2 cols): Core Modules & Recommended Matches */}
        <div className="lg:col-span-2 space-y-6">
          {/* Quick Actions Panel */}
          <div className="glass-card rounded-2xl p-6 border border-white/5">
            <h2 className="text-lg font-bold text-white mb-4 flex items-center justify-between">
              <span>Quick Actions</span>
              <span className="text-xs font-normal text-slate-400">Core Modules</span>
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Link
                to="/resume"
                className="group p-4 rounded-xl bg-surface-900/70 border border-white/5 hover:border-primary-500/30 transition-all hover:bg-surface-900 flex items-start gap-3.5"
              >
                <div className="w-10 h-10 rounded-xl bg-primary-500/10 border border-primary-500/20 flex items-center justify-center text-primary-400 group-hover:scale-105 transition-transform flex-shrink-0">
                  <FileText className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-white group-hover:text-primary-300 transition-colors flex items-center gap-1">
                    Resume Analyzer
                    <ChevronRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Extract skills, experience, and get AI ATS improvement tips.
                  </p>
                </div>
              </Link>

              <Link
                to="/jobs"
                className="group p-4 rounded-xl bg-surface-900/70 border border-white/5 hover:border-accent-cyan/30 transition-all hover:bg-surface-900 flex items-start gap-3.5"
              >
                <div className="w-10 h-10 rounded-xl bg-accent-cyan/10 border border-accent-cyan/20 flex items-center justify-center text-accent-cyan group-hover:scale-105 transition-transform flex-shrink-0">
                  <Briefcase className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-white group-hover:text-accent-cyan transition-colors flex items-center gap-1">
                    Job Discovery
                    <ChevronRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Real jobs synced from external APIs ranked by AI semantic match.
                  </p>
                </div>
              </Link>

              <Link
                to="/skill-gap"
                className="group p-4 rounded-xl bg-surface-900/70 border border-white/5 hover:border-accent-emerald/30 transition-all hover:bg-surface-900 flex items-start gap-3.5"
              >
                <div className="w-10 h-10 rounded-xl bg-accent-emerald/10 border border-accent-emerald/20 flex items-center justify-center text-accent-emerald group-hover:scale-105 transition-transform flex-shrink-0">
                  <Compass className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-white group-hover:text-accent-emerald transition-colors flex items-center gap-1">
                    Skill Gap & Roadmap
                    <ChevronRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Identify missing skills with customized learning paths.
                  </p>
                </div>
              </Link>

              <Link
                to="/interview-prep"
                className="group p-4 rounded-xl bg-gradient-to-br from-primary-950/60 to-surface-900 border border-primary-500/30 hover:border-accent-violet/50 transition-all hover:shadow-glow-sm flex items-start gap-3.5"
              >
                <div className="w-10 h-10 rounded-xl bg-accent-violet/10 border border-accent-violet/30 flex items-center justify-center text-accent-violet group-hover:scale-105 transition-transform flex-shrink-0">
                  <Sparkles className="w-5 h-5" />
                </div>
                <div>
                  <div className="flex items-center gap-1.5">
                    <h3 className="text-sm font-semibold text-white group-hover:text-accent-violet transition-colors">
                      Interview Studio
                    </h3>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-accent-violet/20 text-accent-violet font-semibold">
                      Full Workspace
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-1">
                    Interactive AI mock interviews with instant question evaluation.
                  </p>
                </div>
              </Link>
            </div>
          </div>

          {/* Top Job Matches Preview */}
          <div className="glass-card rounded-2xl p-6 border border-white/5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-lg font-bold text-white">Top Recommended Jobs</h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Semantic match based on your extracted resume skills
                </p>
              </div>
              <Link
                to="/jobs"
                className="text-xs text-primary-400 hover:text-primary-300 font-semibold flex items-center gap-1 transition-colors"
              >
                <span>View all</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {loading ? (
              <div className="py-8 flex justify-center">
                <Loader2 className="w-6 h-6 text-accent-cyan animate-spin" />
              </div>
            ) : jobMatches.length === 0 ? (
              <div className="text-center py-8 space-y-2">
                <Briefcase className="w-8 h-8 text-slate-600 mx-auto" />
                <p className="text-xs text-slate-400">
                  {resumes.length === 0
                    ? 'Upload a resume to generate personalized job matches.'
                    : 'No job matches available yet. Sync jobs from external APIs.'}
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {jobMatches.slice(0, 3).map((job) => (
                  <div
                    key={job.job_id}
                    className="p-4 rounded-xl bg-surface-900/50 border border-white/5 hover:border-white/10 transition-colors flex items-center justify-between gap-4"
                  >
                    <div className="space-y-1 min-w-0">
                      <h4 className="text-sm font-bold text-white truncate">{job.title}</h4>
                      {job.company && (
                        <span className="text-xs text-slate-400 flex items-center gap-1">
                          <Building2 className="w-3 h-3" /> {job.company}
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-3 flex-shrink-0">
                      <span className="px-2.5 py-1 rounded-full bg-accent-emerald/10 border border-accent-emerald/20 text-accent-emerald text-xs font-bold">
                        {job.match_score}% Match
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column (1 col): Profile Readiness & Application Pipeline */}
        <div className="space-y-6">
          {/* Profile Completion Card */}
          <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Target className="w-4 h-4 text-primary-400" />
                Profile Completion
              </h3>
              <span className="text-xs font-bold text-primary-400">{profilePct}%</span>
            </div>

            <div className="w-full bg-surface-900 rounded-full h-2 overflow-hidden border border-white/5">
              <div
                className="bg-primary-500 h-full transition-all duration-500"
                style={{ width: `${profilePct}%` }}
              />
            </div>

            <ul className="text-xs space-y-2 text-slate-300">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
                <span>Account created & verified</span>
              </li>
              <li className="flex items-center gap-2">
                {resumes.length > 0 ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
                ) : (
                  <Clock className="w-3.5 h-3.5 text-accent-amber" />
                )}
                <span>Upload primary resume</span>
              </li>
              <li className="flex items-center gap-2">
                {profile?.target_role ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
                ) : (
                  <Clock className="w-3.5 h-3.5 text-accent-amber" />
                )}
                <span>Set target role & preferences</span>
              </li>
            </ul>

            <Link
              to="/profile"
              className="w-full py-2 rounded-xl bg-surface-900 hover:bg-surface-800 text-xs text-slate-300 font-semibold border border-white/10 transition-colors flex items-center justify-center gap-1"
            >
              <span>Edit Profile</span>
              <ChevronRight className="w-3 h-3" />
            </Link>
          </div>

          {/* Application Tracker Preview */}
          <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <BookmarkCheck className="w-4 h-4 text-accent-violet" />
                Application Pipeline
              </h3>
              <Link to="/tracker" className="text-xs text-accent-violet hover:underline">
                View Tracker
              </Link>
            </div>

            <div className="grid grid-cols-2 gap-3 text-center">
              <div className="p-3 rounded-xl bg-surface-900/60 border border-white/5">
                <span className="text-xl font-bold text-white block">{savedJobs.length}</span>
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Total Tracked</span>
              </div>
              <div className="p-3 rounded-xl bg-surface-900/60 border border-white/5">
                <span className="text-xl font-bold text-accent-cyan block">
                  {savedJobs.filter((j) => j.status === 'applied').length}
                </span>
                <span className="text-[10px] text-slate-400 uppercase tracking-wider">Applied</span>
              </div>
            </div>

            {savedJobs.length > 0 && (
              <div className="text-xs text-slate-400 pt-2 border-t border-white/5">
                Latest: <strong className="text-white">{savedJobs[0].job_title || 'Tracked Role'}</strong>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
