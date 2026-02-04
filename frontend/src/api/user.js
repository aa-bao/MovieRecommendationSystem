import api from './index'

export const userApi = {
  // Update profile
  updateProfile: (data) =>
    api.put('/users/profile', data),

  // Update password
  updatePassword: (data) =>
    api.put('/users/password', data),

  // Upload avatar
  uploadAvatar: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/users/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}
