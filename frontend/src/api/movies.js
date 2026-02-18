import api from './index'

export const moviesApi = {
  // Get movie list
  getMovies: (params) =>
    api.get('/movies/', { params }),

  // Get movie detail
  getMovieDetail: (id) =>
    api.get(`/movies/${id}`),

  // Get hot/trending movies
  getHotMovies: (limit = 10) =>
    api.get('/movies/trending/hot', { params: { limit } }),

  // Get all categories
  getCategories: () =>
    api.get('/movies/categories')
}
