import api from './index'

export const commentsApi = {
  // Create comment
  createComment: (data) =>
    api.post('/comments/', data),

  // Get comments
  getComments: (params) =>
    api.get('/comments/', { params })
}
