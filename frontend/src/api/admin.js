import api from './index'

export const getAdminStats = () => {
  return api.get('/admin/stats/overview')
}

export const getUsers = (params) => {
  return api.get('/admin/users', { params })
}

export const createUser = (data) => {
  return api.post('/admin/users', data)
}

export const updateUser = (userId, data) => {
  return api.put(`/admin/users/${userId}`, data)
}

export const uploadUserAvatar = (userId, file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post(`/admin/users/${userId}/avatar`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export const deleteUser = (userId) => {
  return api.delete(`/admin/users/${userId}`)
}

export const getMoviesAdmin = (params) => {
  return api.get('/admin/movies', { params })
}

export const createMovie = (data) => {
  return api.post('/admin/movies', data)
}

export const updateMovie = (movieId, data) => {
  return api.put(`/admin/movies/${movieId}`, data)
}

export const deleteMovie = (movieId) => {
  return api.delete(`/admin/movies/${movieId}`)
}

export const getRatings = (params) => {
  return api.get('/admin/ratings', { params })
}

export const deleteRating = (ratingId) => {
  return api.delete(`/admin/ratings/${ratingId}`)
}

export const moderateRating = (ratingId, action) => {
  return api.put(`/admin/ratings/${ratingId}/moderate`, { action })
}

export const batchModerateRatings = (ratingIds, action) => {
  return api.post('/admin/ratings/moderate/batch', {
    rating_ids: ratingIds,
    action
  })
}

export const adminApi = {
  getAdminStats,
  getUsers,
  createUser,
  updateUser,
  uploadUserAvatar,
  deleteUser,
  getMoviesAdmin,
  createMovie,
  updateMovie,
  deleteMovie,
  getRatings,
  deleteRating,
  moderateRating,
  batchModerateRatings
}
