import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  Sparkles,
  Play,
  Settings,
  Bot,
  BrainCircuit,
  MessageSquare,
  Award,
  ChevronLeft,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Clock,
  History,
  RotateCcw,
  BookOpen,
  Target,
} from 'lucide-react'
import { interviewAPI } from '../services/api'

export default function InterviewPrepPage() {
  const [view, setView] = useState('setup') // 'setup' | 'interview' | 'results' | 'history'
  
  // Setup state
  const [targetRole, setTargetRole] = useState('Full Stack AI Engineer')
  const [topic, setTopic] = useState('Python, FastAPI & System Design')
  const [interviewType, setInterviewType] = useState('technical')
  const [difficulty, setDifficulty] = useState('medium')
  const [questionCount, setQuestionCount] = useState(5)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Active Session state
  const [session, setSession] = useState(null)
  const [currentQIndex, setCurrentQIndex] = useState(0)
  const [answerText, setAnswerText] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [currentEvaluation, setCurrentEvaluation] = useState(null)
  const [finalReport, setFinalReport] = useState(null)

  // History state
  const [historyList, setHistoryList] = useState([])
  const [historyLoading, setHistoryLoading] = useState(false)

  const handleStartSession = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const data = await interviewAPI.createSession({
        target_role: targetRole,
        experience_level: 'mid',
        interview_type: interviewType,
        difficulty: difficulty,
        total_questions: questionCount,
        job_description: topic,
        ai_mode: 'real',
      })
      setSession(data)
      setCurrentQIndex(0)
      setAnswerText('')
      setCurrentEvaluation(null)
      setView('interview')
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start interview session. Ensure backend is running.')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmitAnswer = async () => {
    if (!answerText.trim()) return
    setSubmitting(true)
    setError(null)
    try {
      const currentQ = session.questions[currentQIndex]
      const evalData = await interviewAPI.submitAnswer(session.id, currentQ.id, answerText.trim())
      setCurrentEvaluation(evalData)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit and evaluate answer.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleNextQuestion = () => {
    if (currentQIndex + 1 < session.questions.length) {
      setCurrentQIndex(prev => prev + 1)
      setAnswerText('')
      setCurrentEvaluation(null)
    } else {
      handleCompleteSession()
    }
  }

  const handleCompleteSession = async () => {
    setLoading(true)
    try {
      const report = await interviewAPI.completeSession(session.id)
      setFinalReport(report)
      setView('results')
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate final report.')
    } finally {
      setLoading(false)
    }
  }

  const loadHistory = async () => {
    setHistoryLoading(true)
    try {
      const list = await interviewAPI.getHistory()
      setHistoryList(list || [])
    } catch (err) {
      console.error(err)
    } finally {
      setHistoryLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-surface-950 text-slate-100 flex flex-col selection:bg-accent-violet selection:text-white">
      {/* Studio Top Navigation Bar */}
      <header className="h-16 px-6 glass border-b border-white/5 flex items-center justify-between sticky top-0 z-40 backdrop-blur-xl">
        <div className="flex items-center gap-4">
          <Link
            to="/dashboard"
            className="flex items-center gap-1.5 text-xs font-semibold text-slate-400 hover:text-white transition-colors px-2.5 py-1.5 rounded-lg bg-surface-900 border border-white/5 hover:border-white/10"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            <span>Return to Dashboard</span>
          </Link>
          <div className="h-4 w-px bg-white/10" />
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-accent-violet/20 border border-accent-violet/40 flex items-center justify-center text-accent-violet">
              <Sparkles className="w-4 h-4" />
            </div>
            <span className="font-bold text-sm tracking-tight text-white">
              GenAI Interview Studio
            </span>
            <span className="text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded bg-accent-violet/20 text-accent-violet border border-accent-violet/30">
              Workspace
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => {
              if (view === 'history') {
                setView('setup')
              } else {
                loadHistory()
                setView('history')
              }
            }}
            className="px-3 py-1.5 rounded-lg bg-surface-900 hover:bg-surface-800 border border-white/10 text-xs font-semibold text-slate-300 transition-colors flex items-center gap-1.5"
          >
            <History className="w-3.5 h-3.5 text-accent-cyan" />
            <span>{view === 'history' ? 'Setup Studio' : 'Past Sessions'}</span>
          </button>
          <span className="w-2 h-2 rounded-full bg-accent-emerald animate-pulse" />
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 max-w-5xl mx-auto w-full p-6 sm:p-10 space-y-8 animate-fade-in">
        {error && (
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-300 text-sm flex items-center gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* 1. SETUP VIEW */}
        {view === 'setup' && (
          <div className="space-y-8">
            <div className="text-center max-w-2xl mx-auto space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-accent-violet/10 border border-accent-violet/30 text-xs font-semibold text-accent-violet">
                <BrainCircuit className="w-3.5 h-3.5" />
                <span>Personalized AI Technical & HR Interviews</span>
              </div>
              <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
                Simulate Real Engineering Rounds
              </h1>
              <p className="text-sm text-slate-400">
                Questions are synthesized based on your uploaded resume skills, target role, and preferred difficulty.
              </p>
            </div>

            <form onSubmit={handleStartSession} className="glass-card rounded-3xl p-8 border border-white/10 shadow-2xl space-y-6">
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <Settings className="w-5 h-5 text-accent-violet" />
                <span>Session Parameters</span>
              </h2>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                    Target Job Role
                  </label>
                  <input
                    type="text"
                    value={targetRole}
                    onChange={(e) => setTargetRole(e.target.value)}
                    required
                    placeholder="e.g. Full Stack Python Developer"
                    className="w-full px-4 py-2.5 bg-surface-900 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-accent-violet"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                    Domain / Focus Skills
                  </label>
                  <input
                    type="text"
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="e.g. FastAPI, MySQL, System Design"
                    className="w-full px-4 py-2.5 bg-surface-900 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-accent-violet"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                    Round Type
                  </label>
                  <select
                    value={interviewType}
                    onChange={(e) => setInterviewType(e.target.value)}
                    className="w-full px-4 py-2.5 bg-surface-900 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-accent-violet"
                  >
                    <option value="technical">Technical Round (Core Skills, Algorithms, System Design)</option>
                    <option value="hr">Behavioral & HR Round (STAR Method, Teamwork)</option>
                    <option value="mixed">Comprehensive Mixed Round</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                    Difficulty Level
                  </label>
                  <select
                    value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value)}
                    className="w-full px-4 py-2.5 bg-surface-900 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-accent-violet"
                  >
                    <option value="easy">Entry Level / Fundamentals</option>
                    <option value="medium">Intermediate (Production Trade-offs)</option>
                    <option value="hard">Advanced (Senior Architectural Scenarios)</option>
                  </select>
                </div>

                <div className="sm:col-span-2">
                  <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
                    Number of Questions
                  </label>
                  <select
                    value={questionCount}
                    onChange={(e) => setQuestionCount(Number(e.target.value))}
                    className="w-full px-4 py-2.5 bg-surface-900 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-accent-violet"
                  >
                    <option value={3}>3 Questions (Quick Sprint - 10 mins)</option>
                    <option value={5}>5 Questions (Standard Round - 20 mins)</option>
                    <option value={8}>8 Questions (In-Depth Evaluation - 35 mins)</option>
                  </select>
                </div>
              </div>

              <div className="pt-4 border-t border-white/5 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div className="flex items-center gap-2 text-xs text-slate-400">
                  <ShieldCheck className="w-4 h-4 text-accent-emerald" />
                  <span>Real-time evaluation with scoring, key missing concepts, and ideal answers</span>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full sm:w-auto px-8 py-3 rounded-xl bg-gradient-to-r from-accent-violet to-primary-600 hover:from-accent-violet/90 hover:to-primary-500 text-white font-bold text-sm shadow-glow flex items-center justify-center gap-2 transition-all disabled:opacity-50"
                >
                  {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4 fill-white" />}
                  <span>{loading ? 'Initializing Simulation…' : 'Begin AI Interview Simulation'}</span>
                </button>
              </div>
            </form>
          </div>
        )}

        {/* 2. LIVE INTERVIEW WORKSPACE */}
        {view === 'interview' && session && (
          <div className="space-y-6 animate-fade-in">
            {/* Header progress */}
            <div className="glass-card rounded-2xl p-4 border border-white/5 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <span className="px-3 py-1 rounded-full bg-accent-violet/20 border border-accent-violet/30 text-xs font-bold text-accent-violet">
                  Question {currentQIndex + 1} of {session.questions.length}
                </span>
                <span className="text-xs text-slate-400 font-medium">
                  {session.questions[currentQIndex]?.category || 'Technical'} • {session.difficulty}
                </span>
              </div>
              <div className="w-48 bg-surface-900 rounded-full h-2 overflow-hidden border border-white/5">
                <div
                  className="bg-accent-violet h-full transition-all duration-300"
                  style={{ width: `${((currentQIndex + 1) / session.questions.length) * 100}%` }}
                />
              </div>
            </div>

            {/* Question Card */}
            <div className="glass-card rounded-3xl p-8 border border-white/10 space-y-4">
              <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-2xl bg-accent-violet/20 border border-accent-violet/30 flex items-center justify-center text-accent-violet flex-shrink-0 font-bold">
                  Q{currentQIndex + 1}
                </div>
                <div className="space-y-2">
                  <h2 className="text-xl font-bold text-white leading-relaxed">
                    {session.questions[currentQIndex]?.question_text}
                  </h2>
                  <p className="text-xs text-slate-400">
                    Provide a structured response. Mention definitions, real-world examples, and edge cases.
                  </p>
                </div>
              </div>

              {/* Candidate Answer Input */}
              <div className="pt-4 space-y-3">
                <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider">
                  Your Answer
                </label>
                <textarea
                  rows={6}
                  value={answerText}
                  onChange={(e) => setAnswerText(e.target.value)}
                  disabled={submitting || currentEvaluation != null}
                  placeholder="Draft your answer here. Explain your approach and reasoning clearly..."
                  className="w-full p-4 bg-surface-900/80 border border-white/10 rounded-2xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-accent-violet resize-none disabled:opacity-75"
                />

                {!currentEvaluation ? (
                  <button
                    onClick={handleSubmitAnswer}
                    disabled={submitting || !answerText.trim()}
                    className="px-6 py-2.5 rounded-xl bg-accent-violet hover:bg-accent-violet/90 text-white font-semibold text-sm transition-colors disabled:opacity-50 flex items-center gap-2"
                  >
                    {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Bot className="w-4 h-4" />}
                    <span>{submitting ? 'Evaluating with AI…' : 'Submit for AI Evaluation'}</span>
                  </button>
                ) : (
                  <div className="space-y-6 pt-4 animate-fade-in">
                    {/* Rubric Evaluation Display */}
                    <div className="p-6 rounded-2xl bg-surface-900 border border-accent-violet/30 space-y-4">
                      <div className="flex items-center justify-between border-b border-white/5 pb-3">
                        <span className="text-sm font-bold text-white flex items-center gap-2">
                          <CheckCircle2 className="w-4 h-4 text-accent-emerald" />
                          AI Rubric Score
                        </span>
                        <div className="flex gap-4 text-xs font-bold">
                          <span className="text-accent-emerald">Relevance: {Math.round(currentEvaluation.relevance_score * 100)}%</span>
                          <span className="text-accent-cyan">Accuracy: {Math.round(currentEvaluation.accuracy_score * 100)}%</span>
                          <span className="text-accent-amber">Completeness: {Math.round(currentEvaluation.completeness_score * 100)}%</span>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                        {currentEvaluation.strengths && (
                          <div className="space-y-1">
                            <span className="font-semibold text-accent-emerald">Strengths:</span>
                            <ul className="list-disc list-inside text-slate-300 space-y-0.5">
                              {currentEvaluation.strengths.map((s, i) => <li key={i}>{s}</li>)}
                            </ul>
                          </div>
                        )}
                        {currentEvaluation.weaknesses && (
                          <div className="space-y-1">
                            <span className="font-semibold text-accent-amber">Improvement Areas:</span>
                            <ul className="list-disc list-inside text-slate-300 space-y-0.5">
                              {currentEvaluation.weaknesses.map((w, i) => <li key={i}>{w}</li>)}
                            </ul>
                          </div>
                        )}
                      </div>

                      {currentEvaluation.suggestions && (
                        <p className="text-xs text-slate-300 bg-surface-950/60 p-3 rounded-xl border border-white/5">
                          <strong className="text-primary-400">Coach Suggestion: </strong>
                          {currentEvaluation.suggestions}
                        </p>
                      )}

                      {currentEvaluation.sample_answer && (
                        <div className="text-xs text-slate-400 bg-surface-950/40 p-3 rounded-xl border border-white/5 space-y-1">
                          <span className="font-semibold text-white">Model Reference Answer:</span>
                          <p>{currentEvaluation.sample_answer}</p>
                        </div>
                      )}
                    </div>

                    <button
                      onClick={handleNextQuestion}
                      className="px-6 py-2.5 rounded-xl bg-primary-600 hover:bg-primary-500 text-white font-semibold text-sm transition-colors flex items-center gap-2"
                    >
                      <span>{currentQIndex + 1 < session.questions.length ? 'Proceed to Next Question' : 'Complete Session & View Report'}</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* 3. REPORT / RESULTS VIEW */}
        {view === 'results' && finalReport && (
          <div className="space-y-8 animate-fade-in max-w-4xl mx-auto">
            <div className="text-center space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-accent-emerald/10 border border-accent-emerald/30 text-xs font-semibold text-accent-emerald">
                <Award className="w-3.5 h-3.5" />
                <span>Simulation Complete</span>
              </div>
              <h1 className="text-3xl font-extrabold text-white">Interview Performance Report</h1>
              <p className="text-sm text-slate-400">Here is how your responses performed against industry standards.</p>
            </div>

            {/* Overall Score Banner */}
            <div className="glass-card rounded-3xl p-8 border border-white/10 flex flex-col sm:flex-row items-center justify-between gap-6">
              <div className="space-y-2 text-center sm:text-left">
                <span className="text-xs uppercase font-bold text-accent-violet tracking-wider">Overall Score</span>
                <div className="flex items-baseline gap-2">
                  <span className="text-5xl font-black text-white">{finalReport.overall_score}</span>
                  <span className="text-slate-400 text-lg font-bold">/ 100</span>
                </div>
                <p className="text-xs text-slate-400">
                  {finalReport.overall_score >= 80 ? 'Excellent readiness! You demonstrated deep technical clarity.' : 'Solid effort. Address the revision plan below to elevate your score.'}
                </p>
              </div>

              {finalReport.category_scores && (
                <div className="flex flex-wrap gap-4 text-center">
                  {Object.entries(finalReport.category_scores).map(([k, v]) => (
                    <div key={k} className="p-3 rounded-2xl bg-surface-900 border border-white/5 min-w-[100px]">
                      <span className="text-lg font-bold text-accent-cyan block">{v}</span>
                      <span className="text-[10px] text-slate-400 uppercase tracking-wider">{k}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Revision Plan */}
            {finalReport.revision_plan && (
              <div className="glass-card rounded-3xl p-8 border border-white/10 space-y-4">
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <BookOpen className="w-5 h-5 text-primary-400" />
                  Personalized Revision Plan
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {Object.entries(finalReport.revision_plan).map(([topic, desc]) => (
                    <div key={topic} className="p-4 rounded-2xl bg-surface-900/60 border border-white/5 space-y-1">
                      <span className="text-xs font-bold text-accent-amber block">{topic}</span>
                      <p className="text-xs text-slate-300">{desc}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="flex justify-center gap-4">
              <button
                onClick={() => setView('setup')}
                className="px-6 py-2.5 rounded-xl bg-surface-900 hover:bg-surface-800 border border-white/10 text-white text-sm font-semibold transition-colors flex items-center gap-2"
              >
                <RotateCcw className="w-4 h-4" />
                Start Another Session
              </button>
              <Link
                to="/dashboard"
                className="px-6 py-2.5 rounded-xl bg-primary-600 hover:bg-primary-500 text-white text-sm font-semibold transition-colors flex items-center gap-2"
              >
                Return to Dashboard
              </Link>
            </div>
          </div>
        )}

        {/* 4. HISTORY VIEW */}
        {view === 'history' && (
          <div className="space-y-6 animate-fade-in max-w-4xl mx-auto">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-white">Past Interview Sessions</h2>
                <p className="text-xs text-slate-400">Review your historical simulations and overall score trajectory.</p>
              </div>
              <button
                onClick={() => setView('setup')}
                className="px-4 py-2 rounded-xl bg-accent-violet hover:bg-accent-violet/90 text-white text-xs font-semibold transition-colors"
              >
                + New Session
              </button>
            </div>

            {historyLoading ? (
              <div className="flex justify-center py-12">
                <Loader2 className="w-6 h-6 text-accent-cyan animate-spin" />
              </div>
            ) : historyList.length === 0 ? (
              <div className="glass-card rounded-2xl p-12 text-center border border-white/5 space-y-2">
                <History className="w-10 h-10 text-slate-600 mx-auto" />
                <h4 className="text-sm font-bold text-white">No sessions recorded yet</h4>
                <p className="text-xs text-slate-400">Launch a technical round to start tracking your performance history.</p>
              </div>
            ) : (
              <div className="space-y-3">
                {historyList.map((s) => (
                  <div key={s.id} className="glass-card rounded-2xl p-5 border border-white/5 flex items-center justify-between gap-4">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-bold text-white">{s.target_role}</span>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-surface-900 border border-white/10 text-slate-300">
                          {s.interview_type} • {s.difficulty}
                        </span>
                      </div>
                      <span className="text-[10px] text-slate-500 block">
                        {new Date(s.created_at).toLocaleDateString()} at {new Date(s.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </div>

                    <div className="flex items-center gap-4">
                      {s.overall_score != null ? (
                        <div className="text-right">
                          <span className="text-lg font-black text-accent-emerald">{s.overall_score}</span>
                          <span className="text-[10px] text-slate-500 block uppercase">Score</span>
                        </div>
                      ) : (
                        <span className="text-xs text-accent-amber font-semibold">{s.status}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
