import api from './index'

/**
 * 管理员API
 */

// ==================== 数据统计 ====================

/**
 * 获取管理员概览统计数据
 */
export const getAdminStats = () => {
  return api.get('/admin/stats/overview')
}

// ==================== 用户管理 ====================

/**
 * 获取用户列表（管理员）
 */
export const getUsers = (params) => {
  return api.get('/admin/users', { params })
}

/**
 * 更新用户信息（管理员）
 */
export const updateUser = (userId, data) => {
  return api.put(`/admin/users/${userId}`, data)
}

/**
 * 删除用户（管理员）
 */
export const deleteUser = (userId) => {
  return api.delete(`/admin/users/${userId}`)
}

// ==================== 电影管理 ====================

/**
 * 获取电影列表（管理员）
 */
export const getMoviesAdmin = (params) => {
  return api.get('/admin/movies', { params })
}

/**
 * 创建电影（管理员）
 */
export const createMovie = (data) => {
  return api.post('/admin/movies', data)
}

/**
 * 更新电影（管理员）
 */
export const updateMovie = (movieId, data) => {
  return api.put(`/admin/movies/${movieId}`, data)
}

/**
 * 删除电影（管理员）
 */
export const deleteMovie = (movieId) => {
  return api.delete(`/admin/movies/${movieId}`)
}

// ==================== 评分管理 ====================

/**
 * 获取评分列表（管理员）
 */
export const getRatings = (params) => {
  return api.get('/admin/ratings', { params })
}

/**
 * 删除评分（管理员）
 */
export const deleteRating = (ratingId) => {
  return api.delete(`/admin/ratings/${ratingId}`)
}

// ==================== 评论管理 ====================

/**
 * 获取评论列表（管理员）
 */
export const getComments = (params) => {
  return api.get('/admin/comments', { params })
}

/**
 * 删除评论（管理员）
 */
export const deleteComment = (commentId) => {
  return api.delete(`/admin/comments/${commentId}`)
}

// ==================== 聚合导出 ====================

/**
 * 管理员API对象（聚合所有管理员API方法）
 */
export const adminApi = {
  // 数据统计
  getAdminStats,

  // 用户管理
  getUsers,
  updateUser,
  deleteUser,

  // 电影管理
  getMoviesAdmin,
  createMovie,
  updateMovie,
  deleteMovie,

  // 评分管理
  getRatings,
  deleteRating,

  // 评论管理
  getComments,
  deleteComment,
}
