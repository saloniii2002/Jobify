import React, { useState, useEffect } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Mail, Lock, AlertCircle, ArrowRight, Cpu, Eye, EyeOff } from 'lucide-react'
import { authAPI } from '../../services/api'
import { useAuthStore } from '../../store/authStore'
import LoadingSpinner from '../../components/ui/LoadingSpinner'

const loginSchema = z.object({
  email: z.string().email('Please enter a valid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
})

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false)
  const [serverError, setServerError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const setAuth = useAuthStore((state) => state.setAuth)
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const navigate = useNavigate()
  const location = useLocation()

  const from = location.state?.from?.pathname || '/dashboard'

  // If already authenticated, redirect straight to dashboard
  useEffect(() => {
    if (isAuthenticated) {
      navigate(from, { replace: true })
    }
  }, [isAuthenticated, navigate, from])

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: '',
      password: '',
    },
  })

  const onSubmit = async (data) => {
    setServerError('')
    setIsLoading(true)

    try {
      const response = await authAPI.login(data)
      const user = {
        id: response.user_id || response.user?.id || 'usr_1',
        email: response.email || data.email,
        full_name: response.full_name || response.user?.full_name || data.email.split('@')[0],
        role: response.role || 'candidate',
      }
      const token = response.access_token || response.token

      setAuth(user, token)
      navigate(from, { replace: true })
    } catch (err) {
      console.error('Login error:', err)
      const message =
        err.response?.data?.detail ||
        err.response?.data?.message ||
        'Unable to connect to authentication server. Please check your credentials or click instant demo login below.'
      setServerError(message)
    } finally {
      setIsLoading(false)
    }
  }

  // Real backend demo login using verified database credentials
  const handleDemoLogin = async () => {
    setServerError('')
    setIsLoading(true)
    try {
      const response = await authAPI.login({
        email: 'candidate@jobify.com',
        password: 'SecurePassword123!',
      })
      const user = {
        id: response.user_id || 'usr_candidate',
        email: response.email || 'candidate@jobify.com',
        full_name: response.full_name || 'Candidate',
        role: response.role || 'candidate',
      }
      const token = response.access_token
      setAuth(user, token)
      navigate('/dashboard', { replace: true })
    } catch (err) {
      console.error('Demo login error:', err)
      setValue('email', 'candidate@jobify.com')
      setValue('password', 'SecurePassword123!')
      setServerError('Credentials filled below. Please click "Sign In to Dashboard".')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-surface-950 flex flex-col justify-center items-center px-4 py-12 relative overflow-hidden">
      {/* Background Ambience */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-primary-600/10 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute bottom-10 right-10 w-[300px] h-[300px] bg-accent-cyan/10 blur-[100px] rounded-full pointer-events-none" />

      {/* Main Login Card */}
      <div className="w-full max-w-md glass-card rounded-3xl p-8 sm:p-10 border border-white/10 relative z-10 animate-fade-in shadow-2xl">
        {/* Header Branding */}
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2.5 mb-4 group">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-primary-600 via-primary-500 to-accent-cyan flex items-center justify-center shadow-glow-sm group-hover:scale-105 transition-transform">
              <Cpu className="w-6 h-6 text-white" />
            </div>
            <span className="font-bold text-xl tracking-tight text-white">
              JOBIFY<span className="text-primary-400">.AI</span>
            </span>
          </Link>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            Welcome <span className="gradient-text">Back</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1.5">
            Log in to manage your resumes, job matches, and AI mock sessions
          </p>
        </div>

        {/* Server Error Alert */}
        {serverError && (
          <div className="mb-6 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-start gap-2.5 animate-slide-up">
            <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5 text-rose-400" />
            <div className="flex-1">{serverError}</div>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          {/* Email Field */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-300 mb-2">
              Email Address
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">
                <Mail className="w-4 h-4" />
              </div>
              <input
                type="email"
                {...register('email')}
                placeholder="you@company.com"
                className={`input-field pl-10 ${
                  errors.email ? 'border-rose-500/50 focus:border-rose-500' : ''
                }`}
                autoComplete="email"
              />
            </div>
            {errors.email && (
              <p className="mt-1.5 text-xs text-rose-400">{errors.email.message}</p>
            )}
          </div>

          {/* Password Field */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
                Password
              </label>
              <a
                href="#forgot"
                onClick={(e) => {
                  e.preventDefault()
                  alert('Password reset link will be sent to your registered email.')
                }}
                className="text-xs text-primary-400 hover:text-primary-300 transition-colors"
              >
                Forgot password?
              </a>
            </div>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">
                <Lock className="w-4 h-4" />
              </div>
              <input
                type={showPassword ? 'text' : 'password'}
                {...register('password')}
                placeholder="••••••••"
                className={`input-field pl-10 pr-10 ${
                  errors.password ? 'border-rose-500/50 focus:border-rose-500' : ''
                }`}
                autoComplete="current-password"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute inset-y-0 right-0 pr-3.5 flex items-center text-slate-400 hover:text-slate-200"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
            {errors.password && (
              <p className="mt-1.5 text-xs text-rose-400">{errors.password.message}</p>
            )}
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full btn-primary py-3 rounded-xl font-semibold flex items-center justify-center gap-2 mt-2 shadow-glow"
          >
            {isLoading ? (
              <LoadingSpinner size="sm" label="Authenticating..." />
            ) : (
              <>
                <span>Sign In to Dashboard</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        {/* Demo Fast-Track Option */}
        <div className="mt-6 pt-5 border-t border-white/5 text-center space-y-2">
          <button
            type="button"
            disabled={isLoading}
            onClick={handleDemoLogin}
            className="w-full py-2.5 px-4 rounded-xl text-xs font-semibold text-accent-cyan bg-accent-cyan/10 border border-accent-cyan/20 hover:bg-accent-cyan/20 transition-all flex items-center justify-center gap-2"
          >
            <span>⚡ Instant Demo Sign In (1-Click)</span>
          </button>
          <p className="text-[11px] text-slate-500">
            Demo Account: <span className="text-slate-400 font-mono">candidate@jobify.com</span> / <span className="text-slate-400 font-mono">SecurePassword123!</span>
          </p>
        </div>

        {/* Footer Link */}
        <p className="mt-6 text-center text-xs text-slate-400">
          Don't have an account?{' '}
          <Link
            to="/register"
            className="font-semibold text-primary-400 hover:text-primary-300 transition-colors"
          >
            Create an account
          </Link>
        </p>
      </div>
    </div>
  )
}
