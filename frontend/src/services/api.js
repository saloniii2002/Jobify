import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to attach JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor to handle auth expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      useAuthStore.getState().logout()
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const authAPI = {
  register: async (userData) => {
    const response = await api.post('/auth/register', userData)
    return response.data
  },

  login: async (credentials) => {
    const response = await api.post('/auth/login', credentials)
    return response.data
  },

  me: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },
}

export const profileAPI = {
  get: async () => {
    const response = await api.get('/profile/')
    return response.data
  },

  update: async (profileData) => {
    const response = await api.put('/profile/', profileData)
    return response.data
  },
}

export const resumeAPI = {
  upload: async (file, onUploadProgress) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/resume/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress,
    })
    return response.data
  },

  list: async () => {
    const response = await api.get('/resume/')
    return response.data
  },

  get: async (resumeId) => {
    const response = await api.get(`/resume/${resumeId}`)
    return response.data
  },

  delete: async (resumeId) => {
    const response = await api.delete(`/resume/${resumeId}`)
    return response.data
  },

  select: async (resumeId) => {
    const response = await api.post(`/resume/${resumeId}/select`)
    return response.data
  },
}

export const jobsAPI = {
  list: async (page = 1, size = 20) => {
    const response = await api.get(`/jobs/?page=${page}&size=${size}`)
    return response.data
  },
  get: async (jobId) => {
    const response = await api.get(`/jobs/${jobId}`)
    return response.data
  },
}

export const matchAPI = {
  getMatches: async (page = 1, size = 10) => {
    const response = await api.get(`/match/?page=${page}&size=${size}`)
    return response.data
  },
}

export const savedJobsAPI = {
  list: async () => {
    const response = await api.get('/saved-jobs/')
    return response.data
  },
  save: async (jobId, notes = '') => {
    const response = await api.post(`/saved-jobs/${jobId}/save`, { notes })
    return response.data
  },
  updateStatus: async (id, status, notes = '') => {
    const response = await api.patch(`/saved-jobs/${id}/status`, { status, notes })
    return response.data
  },
  remove: async (id) => {
    const response = await api.delete(`/saved-jobs/${id}`)
    return response.data
  },
}

export const skillGapAPI = {
  analyze: async (targetRole) => {
    const response = await api.post('/skill-gap/analyze', { target_role: targetRole })
    return response.data
  },
  get: async () => {
    const response = await api.get('/skill-gap/')
    return response.data
  },
}

export const interviewAPI = {
  createSession: async (config) => {
    const response = await api.post('/interview/sessions', config)
    return response.data
  },
  getSession: async (sessionId) => {
    const response = await api.get(`/interview/sessions/${sessionId}`)
    return response.data
  },
  submitAnswer: async (sessionId, questionId, answerText) => {
    const response = await api.post(`/interview/sessions/${sessionId}/answers`, {
      session_id: sessionId,
      question_id: questionId,
      answer_text: answerText,
    })
    return response.data
  },
  completeSession: async (sessionId) => {
    const response = await api.post(`/interview/sessions/${sessionId}/complete`)
    return response.data
  },
  getReport: async (sessionId) => {
    const response = await api.get(`/interview/sessions/${sessionId}/report`)
    return response.data
  },
  getHistory: async () => {
    const response = await api.get('/interview/history')
    return response.data
  },
  getStats: async () => {
    const response = await api.get('/interview/stats')
    return response.data
  },
}

export default api
