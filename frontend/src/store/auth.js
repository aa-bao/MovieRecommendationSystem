import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(null)
  const loading = ref(false)
  const initialized = ref(false)

  const isAuthenticated = computed(() => !!token.value)

  // Initialize from localStorage and verify token
  const initAuth = async () => {
    const savedToken = localStorage.getItem('access_token')
    const savedUser = localStorage.getItem('user')

    if (savedToken) {
      token.value = savedToken
    }

    if (savedUser) {
      try {
        user.value = JSON.parse(savedUser)
      } catch {
        localStorage.removeItem('user')
      }
    }

    // Verify token with server
    if (token.value) {
      await verifyToken()
    }

    initialized.value = true
  }

  // Register
  const register = async (credentials) => {
    loading.value = true
    try {
      const response = await authApi.register(credentials)
      token.value = response.data.access_token
      user.value = response.data.user

      localStorage.setItem('access_token', response.data.access_token)
      localStorage.setItem('user', JSON.stringify(response.data.user))

      return true
    } catch (error) {
      console.error('Register failed:', error)
      return false
    } finally {
      loading.value = false
    }
  }

  // Login
  const login = async (credentials) => {
    loading.value = true
    try {
      const response = await authApi.login(credentials)
      token.value = response.data.access_token
      user.value = response.data.user

      localStorage.setItem('access_token', response.data.access_token)
      localStorage.setItem('user', JSON.stringify(response.data.user))

      return true
    } catch (error) {
      console.error('Login failed:', error)
      return false
    } finally {
      loading.value = false
    }
  }

  // Logout
  const logout = () => {
    user.value = null
    token.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  // Verify token
  const verifyToken = async () => {
    if (!token.value) return false

    try {
      const response = await authApi.verifyToken()
      user.value = response.data.user
      localStorage.setItem('user', JSON.stringify(response.data.user))
      return true
    } catch (error) {
      console.error('Token verification failed:', error)
      // Token is invalid, clear state
      user.value = null
      token.value = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      return false
    }
  }

  return {
    user,
    token,
    loading,
    isAuthenticated,
    initialized,
    initAuth,
    register,
    login,
    logout,
    verifyToken
  }
})
