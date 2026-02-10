import api from './index'

export const recommendationsApi = {
  // Get personalized recommendations
  getRecommendations: (params = {}) =>
    api.get('/recommendations/', { params }),

  // Get popular recommendations
  getPopular: (limit = 10) =>
    api.get('/recommendations/popular', { params: { limit } }),

  // Get cache status
  getCacheStatus: () =>
    api.get('/recommendations/cache/status')
}
