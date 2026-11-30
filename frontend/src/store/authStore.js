import { create } from 'zustand'

const getInitialUser = () => {
  try {
    const storedUser = localStorage.getItem('user')
    return storedUser ? JSON.parse(storedUser) : null
  } catch (e) {
    console.error('Failed to parse stored user:', e)
    return null
  }
}

const initialToken = localStorage.getItem('token') || null
const initialUser = getInitialUser()

export const useAuthStore = create((set) => ({
  user: initialUser,
  token: initialToken,
  isAuthenticated: Boolean(initialToken),

  setAuth: (user, token) => {
    if (token) {
      localStorage.setItem('token', token)
    }
    if (user) {
      localStorage.setItem('user', JSON.stringify(user))
    }
    set({
      user,
      token,
      isAuthenticated: Boolean(token),
    })
  },

  updateUser: (updatedData) => {
    set((state) => {
      const merged = { ...state.user, ...updatedData }
      localStorage.setItem('user', JSON.stringify(merged))
      return { user: merged }
    })
  },

  logout: () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    set({
      user: null,
      token: null,
      isAuthenticated: false,
    })
  },
}))
