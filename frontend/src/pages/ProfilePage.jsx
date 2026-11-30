import React, { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import {
  User,
  Briefcase,
  MapPin,
  Clock,
  Code,
  FileText,
  Linkedin,
  Github,
  Save,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react'
import { profileAPI } from '../services/api'
import { useAuthStore } from '../store/authStore'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import Toast from '../components/ui/Toast'

export default function ProfilePage() {
  const { user, updateUser } = useAuthStore()
  const [isLoading, setIsLoading] = useState(true)
  const [isSaving, setIsSaving] = useState(false)
  const [toast, setToast] = useState(null)

  const {
    register,
    handleSubmit,
    reset,
    formState: { isDirty },
  } = useForm({
    defaultValues: {
      full_name: user?.full_name || '',
      target_role: '',
      experience_level: 'entry',
      preferred_location: '',
      preferred_job_type: 'full-time',
      skills_summary: '',
      bio: '',
      linkedin_url: '',
      github_url: '',
    },
  })

  useEffect(() => {
    let isMounted = true
    const fetchProfile = async () => {
      try {
        setIsLoading(true)
        const profile = await profileAPI.get()
        if (isMounted && profile) {
          reset({
            full_name: user?.full_name || '',
            target_role: profile.target_role || '',
            experience_level: profile.experience_level || 'entry',
            preferred_location: profile.preferred_location || '',
            preferred_job_type: profile.preferred_job_type || 'full-time',
            skills_summary: profile.skills_summary || '',
            bio: profile.bio || '',
            linkedin_url: profile.linkedin_url || '',
            github_url: profile.github_url || '',
          })
        }
      } catch (err) {
        console.error('Failed to load profile:', err)
        // If offline / demo, keep default
      } finally {
        if (isMounted) setIsLoading(false)
      }
    }

    fetchProfile()
    return () => {
      isMounted = false
    }
  }, [reset, user])

  const onSubmit = async (data) => {
    try {
      setIsSaving(true)
      const updated = await profileAPI.update({
        target_role: data.target_role,
        experience_level: data.experience_level,
        preferred_location: data.preferred_location,
        preferred_job_type: data.preferred_job_type,
        skills_summary: data.skills_summary,
        bio: data.bio,
        linkedin_url: data.linkedin_url,
        github_url: data.github_url,
      })

      if (data.full_name && data.full_name !== user?.full_name) {
        updateUser({ full_name: data.full_name })
      }

      setToast({
        type: 'success',
        message: 'Candidate profile updated successfully!',
      })
    } catch (err) {
      console.error('Update error:', err)
      setToast({
        type: 'error',
        message: err.response?.data?.detail || 'Failed to update profile. Please try again.',
      })
    } finally {
      setIsSaving(false)
    }
  }

  if (isLoading) {
    return (
      <div className="py-20 flex justify-center">
        <LoadingSpinner size="lg" label="Loading candidate profile..." />
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      {/* Toast Alert */}
      {toast && (
        <Toast
          type={toast.type}
          message={toast.message}
          onClose={() => setToast(null)}
        />
      )}

      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
          Candidate Profile
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Define your target career preferences to improve AI job recommendations and interview simulation.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Basic Information */}
        <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <User className="w-4 h-4 text-primary-400" />
            <span>Basic & Contact Info</span>
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Full Name
              </label>
              <input
                type="text"
                {...register('full_name')}
                placeholder="Alex Johnson"
                className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Email Address (Account)
              </label>
              <input
                type="email"
                disabled
                value={user?.email || 'candidate@example.com'}
                className="w-full px-3.5 py-2.5 bg-surface-900/40 border border-white/5 rounded-xl text-sm text-slate-400 cursor-not-allowed"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Professional Bio
            </label>
            <textarea
              rows={3}
              {...register('bio')}
              placeholder="Brief summary of your professional background, passions, and core capabilities..."
              className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
            />
          </div>
        </div>

        {/* Career & Target Preferences */}
        <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-accent-cyan" />
            <span>Target Role & Preferences</span>
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Target Role
              </label>
              <input
                type="text"
                {...register('target_role')}
                placeholder="e.g. AI / Full-Stack Engineer"
                className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Experience Level
              </label>
              <select
                {...register('experience_level')}
                className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
              >
                <option value="entry">Entry Level (0-2 years)</option>
                <option value="mid">Mid Level (2-5 years)</option>
                <option value="senior">Senior Level (5+ years)</option>
                <option value="lead">Lead / Staff</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Preferred Location
              </label>
              <input
                type="text"
                {...register('preferred_location')}
                placeholder="e.g. Bangalore, Hyderabad, Remote"
                className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Preferred Job Type
              </label>
              <select
                {...register('preferred_job_type')}
                className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
              >
                <option value="full-time">Full-time</option>
                <option value="remote">Remote</option>
                <option value="internship">Internship</option>
                <option value="contract">Contract</option>
                <option value="part-time">Part-time</option>
                <option value="any">Any</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Skills Summary (comma separated)
            </label>
            <input
              type="text"
              {...register('skills_summary')}
              placeholder="e.g. Python, FastAPI, React, PyTorch, Docker, MySQL, Tailwind CSS"
              className="w-full px-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
            />
          </div>
        </div>

        {/* External Portfolios & Socials */}
        <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Code className="w-4 h-4 text-accent-emerald" />
            <span>Links & Portfolio</span>
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                LinkedIn Profile URL
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                  <Linkedin className="w-4 h-4" />
                </div>
                <input
                  type="url"
                  {...register('linkedin_url')}
                  placeholder="https://linkedin.com/in/username"
                  className="w-full pl-9 pr-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                GitHub Profile URL
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                  <Github className="w-4 h-4" />
                </div>
                <input
                  type="url"
                  {...register('github_url')}
                  placeholder="https://github.com/username"
                  className="w-full pl-9 pr-3.5 py-2.5 bg-surface-900/80 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500/30"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={isSaving}
            className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-primary-600 to-accent-violet hover:from-primary-500 hover:to-accent-violet text-white text-sm font-semibold shadow-glow-sm hover:shadow-glow transition-all flex items-center gap-2 disabled:opacity-50"
          >
            {isSaving ? (
              <LoadingSpinner size="sm" />
            ) : (
              <>
                <Save className="w-4 h-4" />
                <span>Save Profile Changes</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  )
}
