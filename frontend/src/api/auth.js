import api from './index'

export const authApi = {
  // Register
  register: (data) =>
    api.post('/auth/register', data),

  // Login
  login: (data) =>
    api.post('/auth/login', data),

  // Verify token
  verifyToken: () =>
    api.post('/auth/verify-token')
}
