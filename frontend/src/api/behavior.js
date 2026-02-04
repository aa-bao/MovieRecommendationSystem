import api from './index'

export const behaviorApi = {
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
  deleteBehavior: (movieId, behaviorType) =>
    api.delete('/behavior/', { params: { movie_id: movieId, behavior_type: behaviorType } })
}
