import api from './index'

export const ratingsApi = {
  // Create rating
  createRating: (data) =>
    api.post('/ratings/', data),

  // Get ratings
  getRatings: (params) =>
    api.get('/ratings/', { params }),

  // Get my ratings
  getMyRatings: () =>
    api.get('/ratings/my-ratings'),

  // Get my rating for a specific movie
  getMyMovieRating: (movieId) =>
    api.get('/ratings/my-rating', { params: { movie_id: movieId } }),

  // Get rating distribution for a movie
  getRatingDistribution: (movieId) =>
    api.get(`/ratings/${movieId}/distribution`),

  // Get movie ratings (comments)
  getMovieRatings: (movieId, params = {}) =>
    api.get(`/ratings/movie/${movieId}`, { params })
}
