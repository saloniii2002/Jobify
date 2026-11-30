import React from 'react'
import { Link } from 'react-router-dom'
import {
  Sparkles,
  ArrowRight,
  FileCheck2,
  Briefcase,
  Bot,
  Compass,
  CheckCircle2,
  TrendingUp,
  Cpu,
  Layers,
  Award,
  ShieldCheck,
  ChevronRight,
  LayoutDashboard,
} from 'lucide-react'
import { useAuthStore } from '../store/authStore'

export default function LandingPage() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  return (
    <div className="min-h-screen bg-surface-950 text-slate-100 flex flex-col selection:bg-primary-500 selection:text-white relative overflow-hidden">
      {/* Background ambient decorative glows */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-gradient-radial from-primary-600/15 via-accent-violet/5 to-transparent blur-3xl pointer-events-none" />
      <div className="absolute top-[40%] -left-[200px] w-[600px] h-[600px] bg-accent-cyan/10 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute top-[70%] -right-[200px] w-[600px] h-[600px] bg-accent-violet/10 blur-[140px] rounded-full pointer-events-none" />

      {/* Navigation Header */}
      <header className="sticky top-0 z-40 glass border-b border-white/5 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-primary-600 via-primary-500 to-accent-cyan flex items-center justify-center shadow-glow-sm group-hover:scale-105 transition-transform">
              <Cpu className="w-6 h-6 text-white" />
            </div>
            <div className="flex flex-col">
              <span className="font-bold text-lg tracking-tight text-white flex items-center gap-1.5">
                JOBIFY<span className="text-primary-400">.AI</span>
              </span>
              <span className="text-[10px] uppercase tracking-widest text-slate-400 font-semibold -mt-1">
                Career Intelligence
              </span>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-400">
            <a href="#features" className="hover:text-white transition-colors">
              Features
            </a>
            <a href="#how-it-works" className="hover:text-white transition-colors">
              How It Works
            </a>
            <a href="#metrics" className="hover:text-white transition-colors">
              Platform Impact
            </a>
          </nav>

          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <Link
                to="/dashboard"
                className="btn-primary text-sm px-4 py-2 sm:px-5 sm:py-2.5 rounded-xl flex items-center gap-2"
              >
                <LayoutDashboard className="w-4 h-4" />
                <span>Open Dashboard</span>
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 text-sm font-medium text-slate-300 hover:text-white hover:bg-white/5 rounded-xl transition-all"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="btn-primary text-sm px-4 py-2 sm:px-5 sm:py-2.5 rounded-xl flex items-center gap-2"
                >
                  <span>Get Started</span>
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative pt-20 pb-28 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto flex flex-col items-center text-center">
        {/* Release badge */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/[0.04] border border-white/10 mb-8 animate-fade-in">
          <span className="flex h-2 w-2 rounded-full bg-accent-cyan animate-pulse" />
          <span className="text-xs font-semibold tracking-wide text-slate-300">
            Next-Gen Career Copilot v2.0
          </span>
          <span className="text-xs text-primary-400 font-medium">Explore AI Matching →</span>
        </div>

        {/* Main Headline */}
        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight max-w-4xl leading-[1.1] mb-6">
          Find Your Perfect Career Match with{' '}
          <span className="gradient-text">AI Precision</span>
        </h1>

        {/* Subtitle */}
        <p className="text-lg sm:text-xl text-slate-400 max-w-2xl mb-10 leading-relaxed">
          Elevate your job search with deep semantic resume parsing, personalized skill gap roadmaps, and real-time generative interview prep powered by cutting-edge AI.
        </p>

        {/* Call-to-actions */}
        <div className="flex flex-col sm:flex-row items-center gap-4 w-full sm:w-auto mb-16">
          {isAuthenticated ? (
            <Link
              to="/dashboard"
              className="w-full sm:w-auto btn-primary text-base px-8 py-3.5 rounded-xl shadow-glow font-semibold flex items-center justify-center gap-2"
            >
              <LayoutDashboard className="w-5 h-5" />
              <span>Go to Candidate Dashboard</span>
              <ArrowRight className="w-5 h-5" />
            </Link>
          ) : (
            <>
              <Link
                to="/register"
                className="w-full sm:w-auto btn-primary text-base px-8 py-3.5 rounded-xl shadow-glow font-semibold flex items-center justify-center gap-2"
              >
                <span>Start Free Matching</span>
                <ArrowRight className="w-5 h-5" />
              </Link>
              <Link
                to="/login"
                className="w-full sm:w-auto btn-secondary text-base px-8 py-3.5 rounded-xl font-semibold flex items-center justify-center gap-2"
              >
                <span>Existing Candidate Login</span>
              </Link>
            </>
          )}
        </div>

        {/* Visual Showcase Glass Cards (Floating mockup effect) */}
        <div className="relative w-full max-w-5xl rounded-2xl glass p-2 border border-white/10 shadow-2xl shadow-primary-950/50">
          <div className="rounded-xl bg-surface-900/90 border border-white/5 p-6 sm:p-8 flex flex-col gap-6">
            <div className="flex flex-wrap items-center justify-between border-b border-white/5 pb-4 gap-3">
              <div className="flex items-center gap-3">
                <div className="w-3 h-3 rounded-full bg-rose-500/80" />
                <div className="w-3 h-3 rounded-full bg-amber-500/80" />
                <div className="w-3 h-3 rounded-full bg-emerald-500/80" />
                <span className="text-xs text-slate-400 font-mono ml-2">
                  resume-match-report.json
                </span>
              </div>
              <div className="flex items-center gap-2">
                <span className="badge badge-matched">Match Score: 94%</span>
                <span className="badge badge-accent">Role: Senior Fullstack Engineer</span>
              </div>
            </div>

            {/* Mocked dashboard preview columns */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-left">
              <div className="glass-card p-4 rounded-xl border border-white/5">
                <p className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-2">
                  ATS Resume Compatibility
                </p>
                <div className="text-2xl font-bold text-white mb-2">92 / 100</div>
                <div className="w-full bg-surface-800 rounded-full h-2 overflow-hidden mb-2">
                  <div className="bg-gradient-to-r from-primary-500 to-accent-cyan h-2 rounded-full w-[92%]" />
                </div>
                <p className="text-xs text-emerald-400 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> High ATS Pass Rate
                </p>
              </div>

              <div className="glass-card p-4 rounded-xl border border-white/5">
                <p className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-2">
                  Key Skills Detected
                </p>
                <div className="flex flex-wrap gap-1.5 mt-2">
                  <span className="badge badge-matched text-[11px]">React 18</span>
                  <span className="badge badge-matched text-[11px]">TypeScript</span>
                  <span className="badge badge-matched text-[11px]">FastAPI</span>
                  <span className="badge badge-neutral text-[11px]">Docker</span>
                  <span className="badge badge-missing text-[11px]">GraphQL +2</span>
                </div>
              </div>

              <div className="glass-card p-4 rounded-xl border border-white/5">
                <p className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-2">
                  AI Interview Simulation
                </p>
                <div className="text-sm font-medium text-slate-200 mb-2">
                  "Explain distributed cache coherence in high-scale systems."
                </div>
                <p className="text-xs text-accent-cyan flex items-center gap-1">
                  <Sparkles className="w-3.5 h-3.5" /> Instant real-time feedback
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
        <div className="text-center max-w-3xl mx-auto mb-16">
          <h2 className="text-xs font-bold uppercase tracking-widest text-primary-400 mb-3">
            Core Architecture
          </h2>
          <p className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Designed for Modern Career Growth
          </p>
          <p className="mt-4 text-slate-400 text-base">
            Every feature is fine-tuned to remove guesswork from your job search and accelerate your preparation.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Card 1 */}
          <div className="glass-card p-8 rounded-2xl relative group">
            <div className="w-12 h-12 rounded-xl bg-primary-500/15 border border-primary-500/30 text-primary-400 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <FileCheck2 className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">AI Resume Analysis</h3>
            <p className="text-slate-400 text-sm leading-relaxed mb-6">
              Parse PDFs or Word documents with deep semantic extraction. Identify ATS parseability, quantify impact bullets, and benchmark against top-tier applicants.
            </p>
            <ul className="space-y-2 text-xs text-slate-300 font-medium">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Keyword density & ATS compliance audit
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Action verb & quantitative impact boost
              </li>
            </ul>
          </div>

          {/* Card 2 */}
          <div className="glass-card p-8 rounded-2xl relative group border-primary-500/30 shadow-glow-sm">
            <div className="w-12 h-12 rounded-xl bg-accent-cyan/15 border border-accent-cyan/30 text-accent-cyan flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Briefcase className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">Smart Job Matching</h3>
            <p className="text-slate-400 text-sm leading-relaxed mb-6">
              Move beyond simple keyword queries. Our cosine vector similarity engine scores semantic alignment between your verified profile and real-world requisitions.
            </p>
            <ul className="space-y-2 text-xs text-slate-300 font-medium">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Precision match percentage score
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Automated role & salary band filtering
              </li>
            </ul>
          </div>

          {/* Card 3 */}
          <div className="glass-card p-8 rounded-2xl relative group">
            <div className="w-12 h-12 rounded-xl bg-accent-violet/15 border border-accent-violet/30 text-accent-violet flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Bot className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold text-white mb-3">GenAI Interview Prep</h3>
            <p className="text-slate-400 text-sm leading-relaxed mb-6">
              Simulate technical and behavioral interviews crafted specifically for your target jobs. Receive instant coaching, STAR-method guidance, and improvement feedback.
            </p>
            <ul className="space-y-2 text-xs text-slate-300 font-medium">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Role-specific scenario questions
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-accent-cyan" />
                Rubric-based evaluation & instant tips
              </li>
            </ul>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section id="how-it-works" className="py-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full relative">
        <div className="text-center max-w-3xl mx-auto mb-20">
          <h2 className="text-xs font-bold uppercase tracking-widest text-accent-cyan mb-3">
            Workflow Architecture
          </h2>
          <p className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Four Steps from Resume to Offer
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 relative">
          {/* Step 1 */}
          <div className="glass-card p-6 rounded-2xl relative flex flex-col items-start">
            <div className="w-10 h-10 rounded-full bg-primary-600 text-white font-bold flex items-center justify-center text-sm mb-4 shadow-glow-sm">
              01
            </div>
            <h4 className="text-lg font-bold text-white mb-2">Upload Profile</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Upload your existing resume or fill in your target domains, years of experience, and preferred career path.
            </p>
          </div>

          {/* Step 2 */}
          <div className="glass-card p-6 rounded-2xl relative flex flex-col items-start">
            <div className="w-10 h-10 rounded-full bg-accent-violet text-white font-bold flex items-center justify-center text-sm mb-4 shadow-glow-sm">
              02
            </div>
            <h4 className="text-lg font-bold text-white mb-2">Semantic Extraction</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Our neural pipeline extracts verified skills, experiences, and structural strengths with ATS optimization scores.
            </p>
          </div>

          {/* Step 3 */}
          <div className="glass-card p-6 rounded-2xl relative flex flex-col items-start">
            <div className="w-10 h-10 rounded-full bg-accent-cyan text-slate-950 font-bold flex items-center justify-center text-sm mb-4 shadow-glow-sm">
              03
            </div>
            <h4 className="text-lg font-bold text-white mb-2">Match & Skill Gap</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Compare your profile against thousands of verified jobs and discover immediate learning roadmaps for missing tools.
            </p>
          </div>

          {/* Step 4 */}
          <div className="glass-card p-6 rounded-2xl relative flex flex-col items-start">
            <div className="w-10 h-10 rounded-full bg-accent-emerald text-slate-950 font-bold flex items-center justify-center text-sm mb-4 shadow-glow-sm">
              04
            </div>
            <h4 className="text-lg font-bold text-white mb-2">Mock & Track</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Run custom AI mock interviews tailored to each application and track your entire interview funnel in one dashboard.
            </p>
          </div>
        </div>
      </section>

      {/* Metrics & Impact Section */}
      <section id="metrics" className="py-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
        <div className="rounded-3xl glass p-8 sm:p-12 border border-white/10 relative overflow-hidden">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8 text-center divide-y lg:divide-y-0 lg:divide-x divide-white/10">
            <div className="pt-4 lg:pt-0">
              <p className="text-4xl sm:text-5xl font-extrabold gradient-text mb-2">10k+</p>
              <p className="text-sm font-medium text-slate-400">Jobs Analyzed & Indexed</p>
            </div>
            <div className="pt-4 lg:pt-0">
              <p className="text-4xl sm:text-5xl font-extrabold text-white mb-2">95%</p>
              <p className="text-sm font-medium text-slate-400">Match Accuracy Rate</p>
            </div>
            <div className="pt-4 lg:pt-0">
              <p className="text-4xl sm:text-5xl font-extrabold gradient-text mb-2">500+</p>
              <p className="text-sm font-medium text-slate-400">Active Candidates</p>
            </div>
            <div className="pt-4 lg:pt-0">
              <p className="text-4xl sm:text-5xl font-extrabold text-white mb-2">50+</p>
              <p className="text-sm font-medium text-slate-400">Partner Companies</p>
            </div>
          </div>
        </div>
      </section>

      {/* Final Call to Action */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto text-center">
        <div className="glass-card p-10 sm:p-14 rounded-3xl border border-primary-500/30 relative overflow-hidden">
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white mb-4">
            Ready to Land Your Dream Tech Role?
          </h2>
          <p className="text-slate-300 text-base max-w-xl mx-auto mb-8">
            Create your account in seconds, parse your resume, and discover matching roles with tailored AI prep.
          </p>
          <Link
            to="/register"
            className="btn-primary text-base px-8 py-3.5 rounded-xl shadow-glow font-semibold inline-flex items-center gap-2"
          >
            <span>Create Your Free Account</span>
            <ChevronRight className="w-5 h-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-white/5 py-10 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-4">
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-primary-400" />
          <span className="text-slate-300 font-semibold">JOBIFY</span>
          <span>© {new Date().getFullYear()} AI Resume & Job Matching System. All rights reserved.</span>
        </div>
        <div className="flex items-center gap-6">
          <a href="#features" className="hover:text-slate-300 transition-colors">
            Features
          </a>
          <a href="#how-it-works" className="hover:text-slate-300 transition-colors">
            Architecture
          </a>
          <Link to="/login" className="hover:text-slate-300 transition-colors">
            Candidate Portal
          </Link>
        </div>
      </footer>
    </div>
  )
}
