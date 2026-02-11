import axios from 'axios'
import { ElMessage } from 'element-plus'

// Create separate axios instance for uploads (uses /api/uploads, not /api/v1/uploads)
const uploadApi = axios.create({
  baseURL: '/api/uploads',
  timeout: 30000, // Longer timeout for file uploads
  headers: {
    'Content-Type': 'multipart/form-data'
  }
})

// Add request interceptor for token
uploadApi.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Add response interceptor for error handling
uploadApi.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data
      ? error.response.data.detail || error.response.data.message || '上传失败'
      : '网络错误'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

/**
 * 上传电影图片
 */
export const uploadMovieImage = (movieId, imageType, file) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('image_type', imageType)

  return uploadApi.post(`/upload/${movieId}`, formData)
}

/**
 * 批量上传电影图片
 */
export const batchUploadImages = (movieId, files) => {
  const formData = new FormData()
  if (files.poster) {
    formData.append('poster', files.poster)
  }
  if (files.banner) {
    formData.append('banner', files.banner)
  }

  return uploadApi.post(`/batch-upload/${movieId}`, formData)
}
