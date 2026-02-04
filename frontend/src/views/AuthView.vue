<template>
  <div class="auth-container">
    <div class="auth-box">
      <div class="auth-header">
        <h1>{{ isLogin ? '登录' : '注册' }}</h1>
        <p>{{ isLogin ? '欢迎回来！' : '创建一个新账户' }}</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px" @submit.prevent="handleSubmit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" clearable />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password clearable />
        </el-form-item>

        <el-form-item v-if="!isLogin" label="确认密码" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" show-password clearable />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" native-type="submit" :loading="authStore.loading" style="width: 100%">
            {{ isLogin ? '登录' : '注册' }}
          </el-button>
        </el-form-item>
      </el-form>

      <div class="auth-footer">
        <span>{{ isLogin ? '还没有账户？' : '已有账户？' }}</span>
        <el-link type="primary" @click="toggleMode">
          {{ isLogin ? '立即注册' : '立即登录' }}
        </el-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const authStore = useAuthStore()

const isLogin = ref(true)
const formRef = ref()

const form = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const validateConfirmPassword = (_rule, value, callback) => {
  if (!isLogin.value && value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在 3 到 50 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const toggleMode = () => {
  isLogin.value = !isLogin.value
  formRef.value?.resetFields()
}

const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()

    const success = isLogin.value
      ? await authStore.login({
        username: form.username.trim(),
        password: form.password.trim()
      })
      : await authStore.register({
        username: form.username.trim(),
        password: form.password.trim()
      })

    if (success) {
      ElMessage.success(isLogin.value ? '登录成功！' : '注册成功！')
      router.push('/')
    }
  } catch (error) {
    console.error('Auth failed:', error)
  }
}
</script>

<style scoped>
.auth-container {
  min-height: calc(100vh - 80px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-2xl) var(--space-lg);
  background: var(--gradient-dark);
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.auth-container::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle at center,
      rgba(212, 175, 55, 0.05) 0%,
      transparent 50%);
  animation: float 20s ease-in-out infinite;
  pointer-events: none;
}

.auth-box {
  width: 100%;
  max-width: 440px;
  padding: var(--space-3xl);
  background: var(--cinema-gray);
  border: 1px solid var(--gold-dark);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card), var(--shadow-glow);
  position: relative;
  z-index: 1;
  animation: fade-up 0.6s ease-out;
}

.auth-header {
  text-align: center;
  margin-bottom: var(--space-2xl);
}

.auth-header h1 {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 700;
  color: var(--text-gold);
  margin: 0 0 var(--space-sm) 0;
  text-shadow: 0 2px 10px rgba(212, 175, 55, 0.3);
}

.auth-header p {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
}

/* ==================== 表单样式 ==================== */
:deep(.el-form-item__label) {
  color: var(--text-primary) !important;
  font-weight: 500;
}

:deep(.el-input__wrapper) {
  background: var(--cinema-dark) !important;
  border: 1px solid var(--cinema-silver) !important;
  transition: all var(--transition-base) !important;
}

:deep(.el-input__wrapper:hover) {
  border-color: var(--gold-muted) !important;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: var(--gold-primary) !important;
  box-shadow: var(--glow-gold) !important;
}

:deep(.el-input__inner) {
  color: var(--text-primary) !important;
}

:deep(.el-input__inner::placeholder) {
  color: var(--text-muted) !important;
}

/* 提交按钮 */
:deep(.el-button--primary) {
  width: 100%;
  padding: var(--space-md) 0;
  font-size: var(--text-lg);
  background: var(--gradient-gold) !important;
  border: none !important;
  font-weight: 600;
  letter-spacing: 1px;
  transition: all var(--transition-base) !important;
}

:deep(.el-button--primary:hover) {
  transform: translateY(-2px);
  box-shadow: var(--glow-gold-strong) !important;
}

/* ==================== 页脚 ==================== */
.auth-footer {
  text-align: center;
  margin-top: var(--space-xl);
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.auth-footer span {
  margin-right: var(--space-sm);
}

:deep(.el-link--primary) {
  color: var(--text-gold) !important;
  font-weight: 500;
  transition: all var(--transition-base);
}

:deep(.el-link--primary:hover) {
  color: var(--text-gold-bright) !important;
}
</style>
