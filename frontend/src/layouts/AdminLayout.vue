<template>
  <div class="admin-layout">
    <!-- 侧边栏 -->
    <aside class="admin-sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-header">
        <h2 v-if="!sidebarCollapsed" class="sidebar-title">管理后台</h2>
        <el-icon v-else @click="sidebarCollapsed = false" class="expand-icon">
          <Expand />
        </el-icon>
      </div>

      <nav class="sidebar-nav">
        <router-link v-for="item in menuItems" :key="item.path" :to="item.path" class="nav-item"
          :class="{ active: isActive(item.path) }">
          <el-icon :size="20">
            <component :is="item.icon" />
          </el-icon>
          <span v-if="!sidebarCollapsed" class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <router-link to="/" class="back-link">
          <el-icon :size="20">
            <HomeFilled />
          </el-icon>
          <span v-if="!sidebarCollapsed">返回前台</span>
        </router-link>
      </div>
    </aside>

    <!-- 主内容区 -->
    <div class="admin-main">
      <!-- 顶部栏 -->
      <header class="admin-header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/admin' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentBreadcrumb">
              {{ currentBreadcrumb }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
      </header>

      <!-- 内容区 -->
      <main class="admin-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Expand, Fold,
  DataAnalysis, User, Film, Star, Picture,
  HomeFilled, Cpu
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/store/auth'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const sidebarCollapsed = ref(false)

// 菜单项
const menuItems = [
  { path: '/admin', label: '数据概览', icon: DataAnalysis },
  { path: '/admin/users', label: '用户管理', icon: User },
  { path: '/admin/movies', label: '电影管理', icon: Film },
  { path: '/admin/ratings', label: '评分与评论管理', icon: Star },
  { path: '/admin/banners', label: '轮播图管理', icon: Picture },
  { path: '/admin/recommendations', label: '推荐模型管理', icon: Cpu }
]

// 当前面包屑
const currentBreadcrumb = computed(() => {
  const item = menuItems.find(i => route.path.startsWith(i.path))
  return item?.label || ''
})

// 判断是否激活
const isActive = (path) => {
  if (path === '/admin') {
    return route.path === '/admin'
  }
  return route.path === path || route.path.startsWith(path + '/')
}

// 用户操作
const handleUserAction = async (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      authStore.logout()
      router.push('/auth')
      ElMessage.success('已退出登录')
    } catch {
      // 取消退出
    }
  }
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: var(--cinema-black);
}

/* ==================== 侧边栏 ==================== */
.admin-sidebar {
  width: 240px;
  background: var(--cinema-dark);
  border-right: 1px solid var(--cinema-silver);
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
}

.admin-sidebar.collapsed {
  width: 64px;
}

.sidebar-header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid var(--cinema-silver);
  padding: 0 var(--space-md);
}

.sidebar-title {
  font-family: var(--font-display);
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-gold);
  margin: 0;
}

.expand-icon {
  color: var(--gold-muted);
  cursor: pointer;
  transition: color var(--transition-base);
}

.expand-icon:hover {
  color: var(--gold-primary);
}

.sidebar-nav {
  flex: 1;
  padding: var(--space-lg) 0;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: var(--space-md) var(--space-lg);
  color: var(--text-secondary);
  text-decoration: none;
  transition: all var(--transition-base);
  gap: var(--space-md);
  border-left: 3px solid transparent;
  margin: 0 var(--space-sm);
}

.nav-item:hover {
  color: var(--text-primary);
  background: rgba(212, 175, 55, 0.1);
}

.nav-item.active {
  color: var(--text-gold);
  background: rgba(212, 175, 55, 0.15);
  border-left-color: var(--gold-primary);
}

.nav-label {
  font-size: var(--text-base);
  font-weight: 500;
}

.sidebar-footer {
  padding: var(--space-md);
  border-top: 1px solid var(--cinema-silver);
}

.back-link {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  padding: var(--space-sm) var(--space-md);
  color: var(--text-muted);
  text-decoration: none;
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.back-link:hover {
  color: var(--text-gold);
  background: var(--cinema-gray);
}

/* ==================== 主内容区 ==================== */
.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.admin-header {
  height: 60px;
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--cinema-silver);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--space-xl);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
}

/* ==================== 内容区 ==================== */
.admin-content {
  flex: 1;
  padding: var(--space-2xl);
  overflow-y: auto;
}

/* ==================== 过渡动画 ==================== */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .admin-sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transform: translateX(-100%);
  }

  .admin-sidebar:not(.collapsed) {
    transform: translateX(0);
  }

  .admin-content {
    padding: var(--space-lg);
  }
}
</style>
