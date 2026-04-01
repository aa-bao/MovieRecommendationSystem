import api from './index'

export const behaviorApi = {
  // 获取标签页数据（统一接口）
  getBehaviorTabs: (page = 1, pageSize = 20) =>
    api.get('/behavior/tabs', { params: { page, page_size: pageSize } }),

  // Create behavior
  createBehavior: (data) =>
    api.post('/behavior/', data),

  // Get behavior history
  getBehaviors: (params) =>
    api.get('/behavior/', { params }),

  // Get behavior stats
  getStats: () =>
    api.get('/behavior/stats'),

  // Get interaction status for a movie
  getStatus: (movieId) =>
    api.get('/behavior/status', { params: { movie_id: movieId } }),

  // Delete behavior (e.g. cancel collect)
  deleteBehavior: (movieId, behaviorType, options = {}) =>
    api.delete('/behavior/', { params: { movie_id: movieId, behavior_type: behaviorType }, ...options })
}
