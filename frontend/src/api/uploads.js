import api from './index'

/**
 * 上传电影图片
 */
export const uploadMovieImage = (movieId, imageType, file) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('image_type', imageType)

  return api.post(`/uploads/upload/${movieId}`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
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

  return api.post(`/uploads/batch-upload/${movieId}`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
