import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useAuthStore } from '@/store/auth'
import { authApi } from '@/api/auth'

vi.mock('@/api/auth', () => ({
  authApi: {
    login: vi.fn(),
    register: vi.fn(),
    verifyToken: vi.fn()
  }
}))

describe('auth store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('stores backend error message when login fails', async () => {
    authApi.login.mockRejectedValue({
      response: {
        status: 401,
        data: {
          detail: '用户名或密码错误'
        }
      }
    })

    const store = useAuthStore()
    const success = await store.login({
      username: 'demo',
      password: 'wrong-password'
    })

    expect(success).toBe(false)
    expect(store.errorMessage).toBe('用户名或密码错误')
    expect(store.loading).toBe(false)
  })
})
