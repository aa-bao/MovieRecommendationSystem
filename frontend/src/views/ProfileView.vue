<template>
  <div class="cinema-profile">
    <!-- 顶部区域 -->
    <div class="hero-section">
      <div class="hero-bg-overlay"></div>
      <!-- 背景图 -->
      <div class="hero-bg-image"
        style="background-image: url('https://images.unsplash.com/photo-1536440136628-849c177e76a1?q=80&w=2025&auto=format&fit=crop');">
      </div>

      <div class="container hero-content">
        <div class="user-identity">
          <div class="avatar-container">
            <div class="avatar-ring"></div>
            <el-avatar :size="120" :src="getImageUrl(authStore.user?.avatar)" class="user-avatar">
              {{ authStore.user?.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <div class="online-status"></div>
          </div>
          <div class="user-info">
            <div class="name-row">
              <h1 class="user-name">{{ authStore.user?.username }}</h1>
              <el-tag type="warning" effect="dark" class="level-badge">LV.5 资深影迷</el-tag>
            </div>
            <p class="user-bio">“电影是每秒 24 格的真理。” —— 戈达尔</p>
            <div class="meta-row">
              <span class="join-date">
                <el-icon>
                  <Calendar />
                </el-icon>
                注册于 {{ formatDate(authStore.user?.create_time) }}
              </span>
              <span class="divider">•</span>
              <span class="location">
                <el-icon>
                  <Location />
                </el-icon>
                中国
              </span>
            </div>
          </div>
        </div>

        <!-- 快速统计栏 -->
        <div class="quick-stats">
          <div class="stat-item">
            <span class="stat-num">{{ userStore.stats?.total_ratings || 0 }}</span>
            <span class="stat-desc">已评分</span>
          </div>
          <div class="stat-item">
            <span class="stat-num">{{ userStore.stats?.watchlist_count || 12 }}</span>
            <span class="stat-desc">想看</span>
          </div>
          <div class="stat-item">
            <span class="stat-num">{{ userStore.stats?.favorites_count || 8 }}</span>
            <span class="stat-desc">收藏</span>
          </div>
          <div class="stat-item">
            <span class="stat-num">98%</span>
            <span class="stat-desc">好评率</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="container main-content-wrapper">

      <!-- 导航 Tabs -->
      <div class="tabs-wrapper">
        <el-tabs v-model="activeTab" class="custom-tabs">

          <!-- Tab 1: 评分记录 -->
          <el-tab-pane label="评分记录" name="ratings">
            <div class="tab-panel">
              <div class="section-header">
                <h2>我的观影足迹</h2>
                <el-button text type="primary" @click="navigateToRatings">
                  管理所有评分 <el-icon>
                    <ArrowRight />
                  </el-icon>
                </el-button>
              </div>

              <div class="ratings-timeline">
                <div v-if="userStore.myRatings.length > 0" class="timeline-list">
                  <div v-for="(rating, index) in userStore.myRatings" :key="rating.id" class="timeline-item">
                    <div class="timeline-marker">
                      <div class="marker-dot"></div>
                      <div v-if="index !== userStore.myRatings.length - 1" class="marker-line"></div>
                    </div>
                    <div class="timeline-content">
                      <div class="time-label">{{ formatDate(rating.create_time) }}</div>
                      <div class="movie-card-horizontal" @click="viewMovie(rating.movie_id)">
                        <el-image :src="getImageUrl(rating.movie_poster)" fit="cover" class="mini-poster">
                          <template #error>
                            <div class="image-error"><el-icon>
                                <Picture />
                              </el-icon></div>
                          </template>
                        </el-image>
                        <div class="movie-details">
                          <h4 class="movie-title">{{ rating.movie_title }}</h4>
                          <div class="rating-display">
                            <el-rate v-model="rating.rating" disabled :colors="['#99A9BF', '#F7BA2A', '#FF9900']"
                              size="small" />
                            <span class="score-text">{{ rating.rating }}</span>
                          </div>
                          <p class="short-comment" v-if="rating.comment">"{{ rating.comment }}"</p>
                        </div>
                        <div class="action-btns">
                          <el-button circle size="small" icon="Star" plain></el-button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <el-empty v-else description="还没有评分记录，快去探索电影世界吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 2: 待看片单 -->
          <el-tab-pane label="待看片单" name="watchlist">
            <div class="tab-panel">
              <div class="section-header">
                <h2>待看清单</h2>
                <el-button type="primary" size="small" icon="Plus">添加电影</el-button>
              </div>
              <div class="watchlist-grid">
                <div v-if="filteredMovies('collects').length > 0" v-for="item in filteredMovies('collects')" :key="item.id" class="watchlist-item" @click="viewMovie(item.movie_id)">
                  <div class="wl-poster">
                    <el-image :src="getImageUrl(item.movie?.poster_image)" fit="cover"
                      class="wl-img" />
                    <div class="wl-overlay">
                      <el-tooltip content="标记为看过" placement="top">
                        <el-button circle size="small" type="success" icon="Check"
                          @click.stop="handleMarkAsWatched(item.movie_id)"></el-button>
                      </el-tooltip>
                      <el-tooltip content="移除" placement="top">
                        <el-button circle size="small" type="danger" icon="Delete"
                          @click.stop="handleRemove(item.movie_id)"></el-button>
                      </el-tooltip>
                    </div>
                  </div>
                  <div class="wl-info">
                    <h4>{{ item.movie?.title_cn || item.movie?.title_en }}</h4>
                    <span class="wl-year">{{ item.movie?.release_year || '未知' }} · {{ item.movie?.genres?.join(' / ') || '未知类型' }}</span>
                  </div>
                </div>
                <el-empty v-else description="还没有添加到待看清单的电影，快去探索电影世界吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 3: 我的收藏 -->
          <el-tab-pane label="我的收藏" name="favorites">
            <div class="tab-panel">
              <div class="section-header">
                <h2>收藏的电影</h2>
                <el-button type="primary" size="small" icon="Star">管理收藏</el-button>
              </div>
              <div class="favorites-grid">
                <div v-if="filteredMovies('favorites').length > 0" v-for="item in filteredMovies('favorites')" :key="item.id" class="favorite-item" @click="viewMovie(item.movie_id)">
                  <div class="favorite-poster">
                    <el-image :src="getImageUrl(item.movie?.poster_image)" fit="cover"
                      class="fav-img" />
                    <div class="favorite-overlay">
                      <el-button circle size="small" type="danger" icon="Delete" @click.stop="handleRemove(item.movie_id)"></el-button>
                    </div>
                  </div>
                  <div class="favorite-info">
                    <h4>{{ item.movie?.title_cn || item.movie?.title_en }}</h4>
                    <span class="favorite-year">{{ item.movie?.release_year || '未知' }} · {{ item.movie?.genres?.join(' / ') || '未知类型' }}</span>
                  </div>
                </div>
                <el-empty v-else description="还没有收藏任何电影，快去发现喜欢的电影吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 4: 已看过 -->
          <el-tab-pane label="已看过" name="watched">
            <div class="tab-panel">
              <div class="section-header">
                <h2>已看过的电影</h2>
                <el-button type="primary" size="small" icon="Check">管理已看过</el-button>
              </div>
              <div class="watched-grid">
                <div v-if="filteredMovies('watches').length > 0" v-for="item in filteredMovies('watches')" :key="item.id" class="watched-item" @click="viewMovie(item.movie_id)">
                  <div class="watched-poster">
                    <el-image :src="getImageUrl(item.movie?.poster_image)" fit="cover"
                      class="watched-img" />
                    <div class="watched-overlay">
                      <el-button circle size="small" type="danger" icon="Delete" @click.stop="handleRemove(item.movie_id)"></el-button>
                    </div>
                  </div>
                  <div class="watched-info">
                    <h4>{{ item.movie?.title_cn || item.movie?.title_en }}</h4>
                    <span class="watched-year">{{ item.movie?.release_year || '未知' }} · {{ item.movie?.genres?.join(' / ') || '未知类型' }}</span>
                  </div>
                </div>
                <el-empty v-else description="还没有标记为已看过的电影，快去观看电影吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 4: 历史记录 -->
          <el-tab-pane label="历史记录" name="history">
            <div class="tab-panel">
              <div class="section-header">
                <h2>浏览历史</h2>
                <el-button text type="primary" @click="clearHistory">
                  清空历史 <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              <div class="history-list">
                <div v-if="filteredMovies('histories').length > 0" v-for="item in filteredMovies('histories')" :key="item.id" class="history-item" @click="viewMovie(item.movie_id)">
                  <div class="history-poster">
                    <el-image :src="getImageUrl(item.movie?.poster_image)" fit="cover"
                      class="history-img" />
                  </div>
                  <div class="history-details">
                    <h4>{{ item.movie?.title_cn || item.movie?.title_en }}</h4>
                    <div class="history-meta">
                      <span class="history-time">
                        <el-icon><Clock /></el-icon>
                        {{ formatDate(item.create_time) }}
                      </span>
                      <span class="history-type">{{ item.behavior_type === 'browse' ? '浏览' : '点击' }}</span>
                    </div>
                  </div>
                  <el-button text type="danger" icon="Delete" @click.stop="handleRemove(item.movie_id)"></el-button>
                </div>
                <el-empty v-else description="还没有浏览历史，快去探索电影世界吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 5: 个人设置 -->
          <el-tab-pane label="个人设置" name="settings">
            <div class="tab-panel settings-panel">
              <div class="settings-grid">
                <!-- 基础设置 -->
                <el-card class="setting-card" shadow="hover">
                  <template #header>
                    <div class="card-header-row">
                      <span><el-icon>
                          <User />
                        </el-icon> 账户信息</span>
                    </div>
                  </template>
                  <el-form :model="settingsForm" label-position="top">
                    <el-form-item label="昵称">
                      <el-input v-model="settingsForm.username" placeholder="修改昵称" />
                    </el-form-item>
                    <el-form-item label="个性签名">
                      <el-input type="textarea" v-model="settingsForm.bio" :rows="3" placeholder="说点什么..." />
                    </el-form-item>
                    <el-button type="primary" class="w-100" @click="saveSettings" :loading="loading">保存更改</el-button>
                  </el-form>
                </el-card>

                <!-- 安全设置 -->
                <el-card class="setting-card" shadow="hover">
                  <template #header>
                    <div class="card-header-row">
                      <span><el-icon>
                          <Lock />
                        </el-icon> 安全中心</span>
                    </div>
                  </template>
                  <div class="security-list">
                    <div class="sec-item">
                      <div class="sec-info">
                        <div class="sec-title">登录密码</div>
                        <div class="sec-desc">定期修改密码有助于保护账户安全</div>
                      </div>
                      <el-button text type="primary" @click="showPasswordModal = true">修改</el-button>
                    </div>
                    <el-divider />
                    <div class="sec-item">
                      <div class="sec-info">
                        <div class="sec-title">隐私设置</div>
                        <div class="sec-desc">管理谁可以看到您的观影记录</div>
                      </div>
                      <el-switch v-model="securityForm.privacySettings" />
                    </div>
                  </div>
                </el-card>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  User, Calendar, Location, ArrowRight, Picture, Lock, Plus, Delete, Check, Star, Clock
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
// 假设这些 store 存在
import { useAuthStore } from '../store/auth'
import { useUserStore } from '../store/user'
import { useImageUrl } from '../composables/useImageUrl'
import { behaviorApi } from '../api/behavior'

const { getImageUrl } = useImageUrl()
const router = useRouter()
const authStore = useAuthStore()
const userStore = useUserStore()

const activeTab = ref('ratings')
const loading = ref(false)
const showPasswordModal = ref(false)

// 计算属性：获取过滤后的电影数据
const filteredMovies = (tabKey) => {
  return userStore.tabsData[tabKey] || []
}

const settingsForm = ref({
  username: authStore.user?.username || '',
  bio: '热爱电影，热爱生活。'
})

const securityForm = ref({
  privacySettings: true
})


onMounted(async () => {
  await Promise.all([
    userStore.fetchMyRatings(),
    userStore.fetchStats(),
    userStore.fetchTabsData()
  ])
})

const viewMovie = (id) => router.push(`/movies/${id}`)
const navigateToRatings = () => router.push('/ratings')

const saveSettings = async () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('设置已保存')
  }, 1000)
}

// 处理删除操作
const handleRemove = async (movieId) => {
  try {
    await userStore.cancelBehavior(movieId, activeTab.value)
    userStore.removeFromTab(activeTab.value, movieId)
    ElMessage.warning('已移除')
  } catch (error) {
    console.error('删除失败:', error)
    ElMessage.error('删除失败')
  }
}

// 处理标记为已看
const handleMarkAsWatched = async (movieId) => {
  try {
    await userStore.trackBehavior(movieId, 'watch')
    userStore.removeFromTab('collects', movieId)
    // 添加到已看过列表
    const movie = userStore.tabsData.collects.find(item => item.movie_id === movieId)
    if (movie) {
      userStore.updateTabData('watches', movie)
    }
    ElMessage.success('已标记为看过')
  } catch (error) {
    console.error('标记失败:', error)
    ElMessage.error('标记失败')
  }
}

// 清空历史记录
const clearHistory = async () => {
  try {
    // 遍历所有历史记录并删除
    for (const item of userStore.tabsData.histories) {
      await behaviorApi.deleteBehavior(item.movie_id, item.behavior_type)
    }
    userStore.tabsData.histories = []
    ElMessage.success('历史记录已清空')
  } catch (error) {
    console.error('清空历史记录失败:', error)
    ElMessage.error('清空历史记录失败')
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

<style scoped>
/* 变量定义 */
:root {
  --bg-dark: #0f1014;
  --bg-card: #1b1e26;
  --bg-hover: #252932;
  --primary-gold: #d4af37;
  --text-main: #ffffff;
  --text-sub: #a0a0a0;
  --border-color: #2f333d;
}

.cinema-profile {
  min-height: 100vh;
  background: linear-gradient(180deg, #14161b 0%, #0f1014 100%);
  color: #ffffff;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  padding-bottom: 60px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* --- Hero Section --- */
.hero-section {
  position: relative;
  height: 380px;
  margin-bottom: -80px;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
  border-radius: 0 0 24px 24px;
}

.hero-bg-image {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-size: cover;
  background-position: center;
  filter: blur(8px) brightness(0.6);
  transform: scale(1.1);
  z-index: 0;
}

.hero-bg-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(180deg, rgba(15, 16, 20, 0) 0%, #0f1014 100%);
  z-index: 1;
}

.hero-content {
  position: relative;
  z-index: 2;
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  padding-bottom: 40px;
}

.user-identity {
  display: flex;
  align-items: flex-end;
  gap: 24px;
}

.avatar-container {
  position: relative;
}

.avatar-ring {
  position: absolute;
  inset: -6px;
  border: 2px solid var(--primary-gold);
  border-radius: 50%;
  opacity: 0.6;
  animation: pulse 2s infinite;
}

.user-avatar {
  border: 4px solid #1b1e26;
  background: #252932;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

.online-status {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 16px;
  height: 16px;
  background: #2ecc71;
  border: 3px solid #1b1e26;
  border-radius: 50%;
}

.user-info {
  margin-bottom: 8px;
}

.name-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.user-name {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0;
  letter-spacing: -0.5px;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
}

.level-badge {
  background: rgba(212, 175, 55, 0.2);
  color: var(--primary-gold);
  border: 1px solid var(--primary-gold);
  font-weight: 600;
}

.user-bio {
  color: #d1d5db;
  margin: 0 0 12px 0;
  font-style: italic;
  opacity: 0.9;
}

.meta-row {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #9ca3af;
  font-size: 0.9rem;
}

.divider {
  opacity: 0.3;
}

/* Quick Stats */
.quick-stats {
  display: flex;
  gap: 40px;
  background: rgba(27, 30, 38, 0.8);
  backdrop-filter: blur(12px);
  padding: 20px 30px;
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.stat-item {
  text-align: center;
}

.stat-num {
  display: block;
  font-size: 1.8rem;
  font-weight: 700;
  color: #fff;
  line-height: 1.2;
}

.stat-desc {
  font-size: 0.85rem;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* --- Main Content Wrapper (Full Width) --- */
.main-content-wrapper {
  max-width: 1200px;
  /* 增大宽度以容纳更多内容 */
  margin-top: 100px;
}

/* Tabs Customization */
.tabs-wrapper {
  background: transparent;
}

.tab-panel {
  background: rgba(255, 255, 255, 0.02);
  border-radius: 0 0 16px 16px;
  padding: 32px;
  border: 1px solid var(--border-color);
  border-top: none;
  min-height: 500px;
}

:deep(.el-tabs__nav-wrap) {
  margin-bottom: 32px;
  border-bottom: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.02);
  padding: 0;
  border-radius: 12px 12px 0 0;
}

:deep(.el-tabs__item) {
  color: #9ca3af;
  font-size: 1.1rem;
  font-weight: 500;
  padding: 0 32px;
  height: 64px;
  line-height: 64px;
  transition: all 0.3s ease;
  position: relative;
  margin: 0;
}

:deep(.el-tabs__nav-wrap .el-tabs__item:first-child.is-active) {
  border-radius: 12px 8px 0 0 !important;
  margin-left: 8px !important;
}

:deep(.el-tabs__nav-wrap .el-tabs__item:last-child.is-active) {
  border-radius: 8px 12px 0 0 !important;
  margin-right: 8px !important;
}

:deep(.el-tabs__item:hover) {
  color: var(--primary-gold);
  background: rgba(212, 175, 55, 0.1);
  border-radius: 8px 8px 0 0;
}

:deep(.el-tabs__nav-wrap .el-tabs__item.is-active) {
  color: var(--primary-gold) !important;
  font-weight: 600 !important;
  background: rgba(212, 175, 55, 0.15) !important;
  border-radius: 8px 8px 0 0 !important;
  transform: translateY(2px) !important;
}

:deep(.el-tabs__active-bar) {
  background: linear-gradient(90deg, var(--primary-gold), #ffd700);
  height: 4px;
  border-radius: 2px;
}

/* Content Sections */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
  padding: 0 20px;
  height: 60px;
  background: rgba(255, 255, 255, 0.02);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.section-header h2 {
  margin: 0;
  font-size: 1.5rem;
  color: #fff;
  font-weight: 600;
  background: linear-gradient(135deg, #fff 0%, var(--primary-gold) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.timeline-list {
  position: relative;
  padding-left: 20px;
}

.timeline-item {
  display: flex;
  gap: 24px;
  margin-bottom: 32px;
}

.timeline-marker {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.marker-dot {
  width: 16px;
  height: 16px;
  background: var(--primary-gold);
  border-radius: 50%;
  box-shadow: 0 0 16px rgba(212, 175, 55, 0.6);
  z-index: 2;
  border: 3px solid #1b1e26;
}

.marker-line {
  width: 2px;
  flex: 1;
  background: linear-gradient(to bottom, var(--primary-gold), var(--border-color));
  margin-top: 8px;
  min-height: 40px;
}

.timeline-content {
  flex: 1;
  padding-top: 4px;
}

.time-label {
  font-size: 0.9rem;
  color: var(--primary-gold);
  background: rgba(212, 175, 55, 0.1);
  padding: 4px 12px;
  border-radius: 12px;
  width: fit-content;
  margin-bottom: 16px;
  font-weight: 500;
}

.movie-card-horizontal {
  display: flex;
  gap: 20px;
  background: var(--bg-card);
  padding: 20px;
  border-radius: 16px;
  border: 1px solid var(--border-color);
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.movie-card-horizontal:hover {
  transform: translateY(-4px);
  border-color: var(--primary-gold);
  box-shadow: 0 8px 24px rgba(212, 175, 55, 0.2);
  background: linear-gradient(135deg, #1b1e26 0%, #252932 100%);
}

.mini-poster {
  width: 80px;
  height: 120px;
  border-radius: 8px;
  flex-shrink: 0;
  background: #000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  transition: transform 0.3s ease;
}

.movie-card-horizontal:hover .mini-poster {
  transform: scale(1.05);
}

.image-error {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #4b5563;
}

.movie-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.movie-title {
  margin: 0 0 12px 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.4;
}

.rating-display {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.score-text {
  font-size: 1rem;
  color: var(--primary-gold);
  font-weight: 700;
  background: rgba(212, 175, 55, 0.15);
  padding: 2px 8px;
  border-radius: 8px;
}

.short-comment {
  margin: 0;
  font-size: 0.95rem;
  color: #9ca3af;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.5;
}

.action-btns {
  display: flex;
  align-items: center;
  padding-left: 10px;
}

/* Watchlist Grid */
.watchlist-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 24px;
}

.watchlist-item {
  cursor: pointer;
  transition: transform 0.3s ease;
}

.watchlist-item:hover {
  transform: translateY(-4px);
}

.wl-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 8px;
  background: #252932;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
}

.wl-poster:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

.wl-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.watchlist-item:hover .wl-img {
  transform: scale(1.05);
}

.wl-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  opacity: 0;
  transition: opacity 0.3s;
}

.watchlist-item:hover .wl-overlay {
  opacity: 1;
}

.wl-info h4 {
  margin: 0;
  font-size: 0.95rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.wl-year {
  font-size: 0.8rem;
  color: #6b7280;
}

/* Favorites */
.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 24px;
}

.favorite-item {
  cursor: pointer;
}

.favorite-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 8px;
  background: #252932;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  transition: transform 0.3s ease;
}

.favorite-poster:hover {
  transform: scale(1.05);
}

.fav-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.favorite-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
}

.favorite-item:hover .favorite-overlay {
  opacity: 1;
}

.favorite-info h4 {
  margin: 0;
  font-size: 0.95rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.favorite-year {
  font-size: 0.8rem;
  color: #6b7280;
}

/* Watched */
.watched-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 24px;
}

.watched-item {
  cursor: pointer;
  transition: transform 0.3s ease;
}

.watched-item:hover {
  transform: translateY(-4px);
}

.watched-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 8px;
  background: #252932;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
}

.watched-poster:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

.watched-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.watched-item:hover .watched-img {
  transform: scale(1.05);
}

.watched-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
}

.watched-item:hover .watched-overlay {
  opacity: 1;
}

.watched-info h4 {
  margin: 0;
  font-size: 0.95rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.watched-year {
  font-size: 0.8rem;
  color: #6b7280;
}

/* History */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 16px;
  background: var(--bg-card);
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--border-color);
  transition: all 0.3s ease;
}

.history-item:hover {
  border-color: var(--primary-gold);
  transform: translateX(4px);
}

.history-poster {
  flex-shrink: 0;
}

.history-img {
  width: 80px;
  height: 120px;
  border-radius: 6px;
  object-fit: cover;
}

.history-details {
  flex: 1;
}

.history-details h4 {
  margin: 0 0 8px 0;
  font-size: 1rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.history-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-time {
  font-size: 0.85rem;
  color: #6b7280;
  display: flex;
  align-items: center;
  gap: 6px;
}

.history-type {
  font-size: 0.8rem;
  color: var(--primary-gold);
  background: rgba(212, 175, 55, 0.1);
  padding: 2px 8px;
  border-radius: 12px;
  width: fit-content;
}

/* Settings */
.settings-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.setting-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  color: #fff;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.setting-card:hover {
  border-color: var(--primary-gold);
  box-shadow: 0 4px 16px rgba(212, 175, 55, 0.15);
  transform: translateY(-2px);
}

:deep(.el-card__header) {
  border-bottom: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.02);
  padding: 16px 20px;
}

.card-header-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

:deep(.el-form-item__label) {
  color: #9ca3af;
}

:deep(.el-input__wrapper) {
  background: #0f1014;
  border: 1px solid var(--border-color);
  box-shadow: none;
}

:deep(.el-input__inner) {
  color: #fff;
}

.security-list {
  padding: 10px 0;
}

.sec-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
}

.sec-title {
  font-weight: 500;
  color: #fff;
}

.sec-desc {
  font-size: 0.85rem;
  color: #6b7280;
  margin-top: 4px;
}

.w-100 {
  width: 100%;
  margin-top: 10px;
}

/* Animations */
@keyframes pulse {
  0% {
    transform: scale(1);
    opacity: 0.6;
  }

  50% {
    transform: scale(1.05);
    opacity: 0.3;
  }

  100% {
    transform: scale(1);
    opacity: 0.6;
  }
}

/* Responsive */
@media (max-width: 768px) {
  .hero-content {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .user-identity {
    flex-direction: column;
    align-items: center;
  }

  .quick-stats {
    width: 100%;
    justify-content: space-around;
    box-sizing: border-box;
  }

  .settings-grid {
    grid-template-columns: 1fr;
  }

  .watchlist-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }

  .movie-card-horizontal {
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 16px;
  }

  .movie-details {
    align-items: center;
  }

  .action-btns {
    display: none;
  }

  .mini-poster {
    width: 120px;
    height: 180px;
  }

  .favorites-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }

  .history-item {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .history-img {
    width: 100px;
    height: 150px;
  }

  .history-details {
    width: 100%;
  }

  .history-details h4 {
    text-align: center;
  }

  .history-meta {
    align-items: center;
  }

}
</style>