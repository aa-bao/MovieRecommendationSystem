import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    // Don't show error for 401 - let the auth store handle it
    const isAuthError = error.response?.status === 401
    const silentError = Boolean(error.config?.silentError)

    if (!isAuthError && !silentError) {
      const message = error.response?.data
        ? error.response.data.detail || error.response.data.message || '请求失败'
        : '网络错误'
      ElMessage.error(message)
    }

    // Only redirect to auth on 401 if we're not already on auth page
    if (error.response?.status === 401 && !window.location.pathname.includes('/auth')) {
      // Use auth store to handle logout properly
      import('@/store/auth').then(({ useAuthStore }) => {
        const authStore = useAuthStore()
        authStore.logout()
      })
    }

    return Promise.reject(error)
  }
)

export default api

