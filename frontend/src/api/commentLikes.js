import api from './index'

export const commentLikesApi = {
  // Toggle comment like
  toggleCommentLike: (ratingId) =>
    api.post(`/comment-likes/${ratingId}/like`),

  // Get comment like status
  getCommentLikeStatus: (ratingId) =>
    api.get(`/comment-likes/${ratingId}/like-status`)
}
