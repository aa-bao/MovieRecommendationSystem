<template>
  <header class="app-header">
    <div class="header-container">
      <div class="logo" @click="router.push('/')">
        <el-icon :size="28"><Film /></el-icon>
        <span>个性化推荐影院</span>
      </div>

      <nav class="nav">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/movies" class="nav-link">电影大全</router-link>
        <router-link v-if="authStore.isAuthenticated" to="/recommendations" class="nav-link">
          为您推荐
        </router-link>
        <router-link v-if="authStore.isAuthenticated" to="/profile" class="nav-link">
          个人中心
        </router-link>
        <router-link
          v-if="authStore.user?.is_admin"
          to="/admin"
          class="nav-link nav-link-admin"
        >
          <el-icon><Setting /></el-icon>
          管理后台
        </router-link>
      </nav>

      <div class="user-actions">
        <el-button
          link
          class="action-btn"
          @click="handleSearch"
          title="搜索"
        >
          <el-icon><Search /></el-icon>
        </el-button>
        <el-button
          link
          class="action-btn"
          @click="handleHistory"
          :disabled="!authStore.isAuthenticated"
          :title="authStore.isAuthenticated ? '历史记录' : '请登录查看历史记录'"
        >
          <el-icon><Clock /></el-icon>
        </el-button>

        <template v-if="authStore.isAuthenticated">
          <el-dropdown @command="handleCommand">
            <span class="user-dropdown">
              <el-avatar :size="32" :src="getImageUrl(authStore.user?.avatar)">
                {{ authStore.user?.username?.charAt(0).toUpperCase() }}
              </el-avatar>
              <span class="username">{{ authStore.user?.username }}</span>
              <el-tag v-if="authStore.user?.is_admin" size="small" type="warning" effect="dark" style="margin-left: 8px">
                管理员
              </el-tag>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item v-if="authStore.user?.is_admin" command="admin" divided>
                  管理后台
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" @click="router.push('/auth')" class="login-btn">
            登录 / 注册
          </el-button>
        </template>
      </div>
    </div>
  </header>
  <!-- 占位元素，防止内容被header遮挡 -->
  <div class="header-spacer"></div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { Film, ArrowDown, Setting, Search, Clock } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '../store/auth'
import { useImageUrl } from '../composables/useImageUrl'

const router = useRouter()
const authStore = useAuthStore()
const { getImageUrl } = useImageUrl()

const handleCommand = async (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'admin':
      router.push('/admin')
      break
    case 'logout':
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        authStore.logout()
        ElMessage.success('已退出登录')
        router.push('/')
      } catch {
        // User cancelled
      }
      break
  }
}

const handleSearch = () => {
  router.push('/movies')
}

const handleHistory = () => {
  if (authStore.isAuthenticated) {
    router.push('/profile')
  } else {
    ElMessage.warning('请登录后查看历史记录')
  }
}
</script>

<style scoped>
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(10, 10, 10, 0.8);
  border-bottom: 1px solid var(--glass-border);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  transition: all var(--transition-smooth);
}

.header-container {
  max-width: 1600px;
  margin: 0 auto;
  padding: var(--space-md) var(--space-xl);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-xl);
}

.logo {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 700;
  cursor: pointer;
  user-select: none;
  color: var(--text-gold);
  transition: all var(--transition-base);
}

.logo:hover {
  transform: scale(1.02);
  filter: brightness(1.2);
}

.logo .el-icon {
  color: var(--gold-primary);
  filter: drop-shadow(0 0 8px rgba(212, 175, 55, 0.5));
}

.nav {
  display: flex;
  gap: var(--space-xl);
  flex: 1;
  justify-content: center;
}

.nav-link {
  color: var(--text-secondary);
  text-decoration: none;
  font-weight: 500;
  font-size: var(--text-base);
  transition: all var(--transition-base);
  position: relative;
  padding: var(--space-sm) 0;
}

.nav-link::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 0;
  height: 2px;
  background: var(--gradient-gold);
  transition: width var(--transition-base);
}

.nav-link:hover,
.nav-link.router-link-active {
  color: var(--text-gold);
}

.nav-link:hover::after,
.nav-link.router-link-active::after {
  width: 100%;
}

.nav-link-admin {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  color: var(--gold-primary) !important;
}

.nav-link-admin:hover {
  filter: brightness(1.2);
}

.user-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.action-btn {
  color: var(--text-secondary);
  font-size: var(--text-lg);
  transition: all var(--transition-base);
  padding: var(--space-xs);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
}

.action-btn:hover:not(:disabled) {
  color: var(--text-gold);
  background: var(--cinema-gray);
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  cursor: pointer;
  padding: var(--space-sm) var(--space-md);
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
  background: transparent;
  border: 1px solid transparent;
}

.user-dropdown:hover {
  background: var(--cinema-gray);
  border-color: var(--gold-muted);
}

.username {
  font-weight: 500;
  color: var(--text-primary);
  font-size: var(--text-sm);
}

.login-btn {
  background: linear-gradient(135deg, #d4af37, #f7ef8a) !important;
  border: none;
  padding: var(--space-sm) var(--space-lg);
  font-weight: 600;
  letter-spacing: 0.5px;
  border-radius: var(--radius-md);
  transition: all var(--transition-smooth);
  color: #0a0a0a !important;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
  position: relative;
  overflow: hidden;
}

.login-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.5s;
}

.login-btn:hover::before {
  left: 100%;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 25px rgba(212, 175, 55, 0.5) !important;
  background: linear-gradient(135deg, #f7ef8a, #d4af37) !important;
}

/* 占位元素，高度与header相同 */
.header-spacer {
  height: 72px;
}

@media (max-width: 768px) {
  .header-container {
    padding: var(--space-sm) var(--space-md);
  }

  .nav {
    display: none;
  }

  .logo span {
    display: none;
  }

  .header-spacer {
    height: 60px;
  }
}
</style>
