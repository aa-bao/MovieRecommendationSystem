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
  padding: 10px 12px 12px;
  overflow-y: auto;
}

/* ==================== Admin Global Polish ==================== */
.admin-content :deep(.users-view),
.admin-content :deep(.movies-view),
.admin-content :deep(.ratings-view),
.admin-content :deep(.banners-view),
.admin-content :deep(.recommendation-models-view) {
  margin: 0 auto;
  padding: 0 !important;
}

.admin-content :deep(.page-header) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-md);
  margin-bottom: 10px !important;
  padding: 12px 16px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-lg);
  background: linear-gradient(148deg, rgba(31, 31, 31, 0.84), rgba(17, 20, 28, 0.76));
}

.admin-content :deep(.page-title) {
  margin: 0;
  color: var(--text-gold);
  font-family: var(--font-display);
  font-size: clamp(26px, 3vw, 34px);
}

.admin-content :deep(.page-subtitle) {
  margin: 3px 0 0;
  color: var(--text-secondary);
}

.admin-content :deep(.search-card),
.admin-content :deep(.filter-card),
.admin-content :deep(.table-card),
.admin-content :deep(.model-selection-card),
.admin-content :deep(.task-control-card),
.admin-content :deep(.task-history-card),
.admin-content :deep(.chart-card) {
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  background: linear-gradient(160deg, rgba(31, 31, 31, 0.88), rgba(20, 20, 20, 0.82));
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.22);
}

.admin-content :deep(.search-card),
.admin-content :deep(.filter-card),
.admin-content :deep(.table-card),
.admin-content :deep(.model-selection-card),
.admin-content :deep(.task-section),
.admin-content :deep(.chart-card) {
  margin-bottom: 10px !important;
}

.admin-content :deep(.search-card .el-card__body) {
  padding: 12px 14px;
}

.admin-content :deep(.filter-card .el-card__body) {
  padding: 12px 14px;
}

.admin-content :deep(.table-card .el-card__body) {
  padding: 10px 12px;
}

.admin-content :deep(.search-card .el-form),
.admin-content :deep(.filter-card .el-form) {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 12px;
}

.admin-content :deep(.search-card .el-form-item),
.admin-content :deep(.filter-card .el-form-item) {
  margin-bottom: 0;
}

.admin-content :deep(.el-table) {
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(255, 255, 255, 0.03);
  --el-table-border-color: rgba(255, 255, 255, 0.08);
  color: var(--text-primary);
}

.admin-content :deep(.el-table th.el-table__cell) {
  color: var(--text-secondary);
  font-weight: 600;
  letter-spacing: 0.02em;
  padding-top: 10px;
  padding-bottom: 10px;
}

.admin-content :deep(.el-table td.el-table__cell) {
  border-bottom-color: rgba(255, 255, 255, 0.06);
  padding-top: 10px;
  padding-bottom: 10px;
}

.admin-content :deep(.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell) {
  background: rgba(255, 255, 255, 0.02);
}

.admin-content :deep(.el-table__body tr:hover > td.el-table__cell) {
  background: rgba(212, 175, 55, 0.06);
}

.admin-content :deep(.action-buttons) {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.admin-content :deep(.pagination-container) {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  justify-content: flex-end;
}

.admin-content :deep(.el-dialog) {
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  background: linear-gradient(160deg, rgba(31, 31, 31, 0.96), rgba(20, 20, 20, 0.9));
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.36);
}

.admin-content :deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(255, 255, 255, 0.07);
  margin-right: 0;
  padding: 16px 18px;
}

.admin-content :deep(.el-dialog__title) {
  color: var(--text-primary);
  font-weight: 700;
}

.admin-content :deep(.el-dialog__body) {
  padding: 16px 18px;
}

.admin-content :deep(.el-dialog__footer) {
  padding: 12px 18px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.07);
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
    padding: 8px 8px 10px;
  }

  .admin-content :deep(.page-header) {
    padding: 10px 12px;
    margin-bottom: 8px !important;
  }
}
</style>
