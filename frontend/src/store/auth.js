import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(null)
  const loading = ref(false)
  const initialized = ref(false)
  const errorMessage = ref('')

  const isAuthenticated = computed(() => !!token.value)

  const resolveAuthErrorMessage = (error, fallbackMessage) =>
    error.response?.data?.detail || error.response?.data?.message || fallbackMessage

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
    errorMessage.value = ''
    try {
      const response = await authApi.register(credentials)
      token.value = response.data.access_token
      user.value = response.data.user

      localStorage.setItem('access_token', response.data.access_token)
      localStorage.setItem('user', JSON.stringify(response.data.user))

      return true
    } catch (error) {
      errorMessage.value = resolveAuthErrorMessage(error, '注册失败，请稍后重试')
      console.error('Register failed:', error)
      return false
    } finally {
      loading.value = false
    }
  }

  // Login
  const login = async (credentials) => {
    loading.value = true
    errorMessage.value = ''
    try {
      const response = await authApi.login(credentials)
      token.value = response.data.access_token
      user.value = response.data.user

      localStorage.setItem('access_token', response.data.access_token)
      localStorage.setItem('user', JSON.stringify(response.data.user))

      return true
    } catch (error) {
      errorMessage.value = resolveAuthErrorMessage(error, '登录失败，请检查用户名和密码')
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
    errorMessage.value = ''

    try {
      const response = await authApi.verifyToken()
      user.value = response.data.user
      localStorage.setItem('user', JSON.stringify(response.data.user))
      return true
    } catch (error) {
      errorMessage.value = resolveAuthErrorMessage(error, '登录状态已失效，请重新登录')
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
    errorMessage,
    isAuthenticated,
    initialized,
    initAuth,
    register,
    login,
    logout,
    verifyToken
  }
})
