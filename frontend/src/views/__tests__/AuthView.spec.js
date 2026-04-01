import { defineComponent, h } from 'vue'
import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import AuthView from '@/views/AuthView.vue'

const { push, login, register, ElMessage, mockStore } = vi.hoisted(() => {
  const push = vi.fn()
  const login = vi.fn()
  const register = vi.fn()
  const ElMessage = {
    success: vi.fn(),
    error: vi.fn()
  }

  return {
    push,
    login,
    register,
    ElMessage,
    mockStore: {
      loading: false,
      errorMessage: '',
      login,
      register
    }
  }
})

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push
  })
}))

vi.mock('element-plus', () => ({
  ElMessage
}))

vi.mock('@/store/auth', () => ({
  useAuthStore: () => mockStore
}))

const ElFormStub = defineComponent({
  name: 'ElForm',
  emits: ['submit'],
  setup(_props, { emit, expose, slots }) {
    expose({
      validate: vi.fn().mockResolvedValue(true),
      resetFields: vi.fn()
    })

    return () =>
      h(
        'form',
        {
          onSubmit: (event) => {
            event.preventDefault()
            emit('submit', event)
          }
        },
        slots.default?.()
      )
  }
})

const ElFormItemStub = defineComponent({
  name: 'ElFormItem',
  setup(_props, { slots }) {
    return () => h('div', slots.default?.())
  }
})

const ElInputStub = defineComponent({
  name: 'ElInput',
  props: {
    modelValue: {
      type: String,
      default: ''
    }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    return () =>
      h('input', {
        value: props.modelValue,
        onInput: (event) => emit('update:modelValue', event.target.value)
      })
  }
})

const ElButtonStub = defineComponent({
  name: 'ElButton',
  props: {
    nativeType: {
      type: String,
      default: 'button'
    }
  },
  setup(props, { slots }) {
    return () => h('button', { type: props.nativeType }, slots.default?.())
  }
})

const ElLinkStub = defineComponent({
  name: 'ElLink',
  setup(_props, { slots }) {
    return () => h('button', { type: 'button' }, slots.default?.())
  }
})

describe('AuthView', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockStore.loading = false
    mockStore.errorMessage = ''
  })

  it('shows an error message when login fails', async () => {
    login.mockResolvedValue(false)
    mockStore.errorMessage = '用户名或密码错误'

    const wrapper = mount(AuthView, {
      global: {
        stubs: {
          ElForm: ElFormStub,
          ElFormItem: ElFormItemStub,
          ElInput: ElInputStub,
          ElButton: ElButtonStub,
          ElLink: ElLinkStub
        }
      }
    })

    const inputs = wrapper.findAll('input')
    await inputs[0].setValue('demo')
    await inputs[1].setValue('wrong-password')
    await wrapper.find('form').trigger('submit')

    expect(login).toHaveBeenCalledWith({
      username: 'demo',
      password: 'wrong-password'
    })
    expect(ElMessage.error).toHaveBeenCalledWith('用户名或密码错误')
    expect(push).not.toHaveBeenCalled()
  })
})
