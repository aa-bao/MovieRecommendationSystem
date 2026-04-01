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
             
            </div>
            
            <div class="meta-row">
              <span class="join-date">
                <el-icon>
                  <Calendar />
                </el-icon>
                注册于 {{ formatDate(authStore.user?.create_time) }}
              </span>
              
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
            <span class="stat-num">{{ userStore.stats?.total_collects || 0 }}</span>
            <span class="stat-desc">想看</span>
          </div>
          <div class="stat-item">
            <span class="stat-num">{{ userStore.stats?.total_favorites || 0 }}</span>
            <span class="stat-desc">收藏</span>
          </div>
          <div class="stat-item">
            <span class="stat-num">{{ userStore.stats?.total_watches || 0 }}</span>
            <span class="stat-desc">已看过</span>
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
                            <span class="score-text">{{ Number(rating.rating).toFixed(1) }}</span>
                          </div>
                          <p class="short-comment" v-if="rating.comment">"{{ rating.comment }}"</p>
                          <p class="short-comment muted" v-else>暂无短评</p>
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
              
              <div class="history-grid">
                <div v-if="filteredMovies('histories').length > 0" v-for="item in filteredMovies('histories')" :key="item.id" class="history-item" @click="viewMovie(item.movie_id)">
                  <div class="history-poster">
                    <el-image :src="getImageUrl(item.movie?.poster_image)" fit="cover"
                      class="history-img" />
                    <div class="history-overlay">
                      <el-button circle size="small" type="danger" icon="Delete" @click.stop="handleRemove(item.movie_id)"></el-button>
                    </div>
                    <div class="history-time-badge">
                      <el-icon><Clock /></el-icon>
                      {{ formatDate(item.create_time) }}
                    </div>
                  </div>
                  <div class="history-info">
                    <h4>{{ item.movie?.title_cn || item.movie?.title_en }}</h4>
                    <span class="history-year">{{ item.movie?.release_year || '未知' }} · {{ item.movie?.genres?.join(' / ') || '未知类型' }}</span>
                  </div>
                </div>
                <el-empty v-else description="还没有浏览历史，快去探索电影世界吧！" />
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab 5: 个人设置 -->
          <el-tab-pane label="个人设置" name="settings">
            <div class="tab-panel settings-panel">
              <div class="settings-unified-card-wrap">
                <div class="settings-flow">
                  <div class="settings-section">
                    <div class="card-header-row">
                      <span><el-icon><User /></el-icon> 头像设置</span>
                    </div>
                    <div class="avatar-upload-section">
                      <div class="current-avatar" @click="triggerAvatarUpload">
                        <el-avatar :size="100" :src="getImageUrl(authStore.user?.avatar)" class="upload-avatar-preview">
                          {{ authStore.user?.username?.charAt(0).toUpperCase() }}
                        </el-avatar>
                        <div class="avatar-overlay">
                          <el-icon><Camera /></el-icon>
                          <span>点击更换</span>
                        </div>
                      </div>
                      <input
                        ref="avatarInputRef"
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        style="display: none"
                        @change="handleAvatarChange"
                      />
                      <div class="avatar-tips">
                        <p>支持 JPG、PNG、WebP 格式</p>
                        <p>文件大小不超过 2MB</p>
                      </div>
                    </div>
                  </div>

                  <div class="settings-divider"></div>

                  <div class="settings-section">
                    <div class="card-header-row">
                      <span><el-icon><EditPen /></el-icon> 账户信息</span>
                    </div>
                    <el-form :model="settingsForm" label-position="top">
                      <el-form-item label="昵称">
                        <el-input v-model="settingsForm.username" placeholder="修改昵称" />
                      </el-form-item>
                      <el-button type="primary" class="w-100" @click="saveSettings" :loading="loading">保存更改</el-button>
                    </el-form>
                  </div>

                  <div class="settings-divider"></div>

                  <div class="settings-section">
                    <div class="card-header-row">
                      <span><el-icon><Lock /></el-icon> 安全中心</span>
                    </div>
                    <div class="security-list">
                      <div class="sec-item">
                        <div class="sec-info">
                          <div class="sec-title">登录密码</div>
                          <div class="sec-desc">定期修改密码有助于保护账户安全</div>
                        </div>
                        <el-button text type="primary" @click="showPasswordModal = true">修改</el-button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>

  <!-- 修改密码弹窗 -->
  <el-dialog
    v-model="showPasswordModal"
    title="修改密码"
    width="400px"
    :close-on-click-modal="false"
  >
    <el-form
      ref="passwordFormRef"
      :model="passwordForm"
      :rules="passwordRules"
      label-position="top"
    >
      <el-form-item label="旧密码" prop="oldPassword">
        <el-input
          v-model="passwordForm.oldPassword"
          type="password"
          placeholder="请输入旧密码"
          show-password
        />
      </el-form-item>
      <el-form-item label="新密码" prop="newPassword">
        <el-input
          v-model="passwordForm.newPassword"
          type="password"
          placeholder="请输入新密码"
          show-password
        />
      </el-form-item>
      <el-form-item label="确认新密码" prop="confirmPassword">
        <el-input
          v-model="passwordForm.confirmPassword"
          type="password"
          placeholder="请再次输入新密码"
          show-password
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="showPasswordModal = false">取消</el-button>
        <el-button type="primary" @click="handleUpdatePassword" :loading="passwordLoading">
          确认修改
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  User, Calendar, Location, ArrowRight, Picture, Lock, Plus, Delete, Check, Star, Clock, Camera, EditPen
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
// 假设这些 store 存在
import { useAuthStore } from '../store/auth'
import { useUserStore } from '../store/user'
import { useImageUrl } from '../composables/useImageUrl'
import { behaviorApi } from '../api/behavior'
import { userApi } from '../api/user'

const { getImageUrl } = useImageUrl()
const router = useRouter()
const authStore = useAuthStore()
const userStore = useUserStore()

const activeTab = ref('ratings')
const loading = ref(false)
const showPasswordModal = ref(false)

const tabKeyMap = {
  watchlist: 'collects',
  favorites: 'favorites',
  watched: 'watches',
  history: 'histories'
}

const behaviorTypeMap = {
  watchlist: 'collect',
  favorites: 'favorite',
  watched: 'watch',
  history: 'browse'
}

// 计算属性：获取过滤后的电影数据
const filteredMovies = (tabKey) => {
  return userStore.tabsData[tabKey] || []
}

const settingsForm = ref({
  username: authStore.user?.username || ''
})

const securityForm = ref({
  privacySettings: true
})

// 头像上传相关
const avatarInputRef = ref(null)
const avatarLoading = ref(false)

const triggerAvatarUpload = () => {
  avatarInputRef.value?.click()
}

const handleAvatarChange = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  // 验证文件类型
  const allowedTypes = ['image/jpeg', 'image/png', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    ElMessage.error('只支持 JPG、PNG、WebP 格式的图片')
    return
  }

  // 验证文件大小 (2MB)
  const maxSize = 2 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('图片大小不能超过 2MB')
    return
  }

  avatarLoading.value = true
  try {
    const response = await userApi.uploadAvatar(file)
    // 更新本地用户数据
    if (response.data?.user) {
      authStore.user = response.data.user
      localStorage.setItem('user', JSON.stringify(response.data.user))
    }
    ElMessage.success('头像上传成功')
  } catch (error) {
    console.error('上传头像失败:', error)
    ElMessage.error(error.response?.data?.detail || '头像上传失败')
  } finally {
    avatarLoading.value = false
    // 清空 input 值，允许重复选择同一文件
    event.target.value = ''
  }
}

// 密码修改相关
const passwordFormRef = ref(null)
const passwordLoading = ref(false)
const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.value.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入旧密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleUpdatePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (!valid) return

    passwordLoading.value = true
    try {
      await userApi.updatePassword({
        old_password: passwordForm.value.oldPassword,
        new_password: passwordForm.value.newPassword
      })
      ElMessage.success('密码修改成功')
      showPasswordModal.value = false
      // 重置表单
      passwordForm.value = {
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      }
    } catch (error) {
      console.error('修改密码失败:', error)
      ElMessage.error(error.response?.data?.detail || '密码修改失败')
    } finally {
      passwordLoading.value = false
    }
  })
}


onMounted(async () => {
  // 初始化设置表单
  settingsForm.value.username = authStore.user?.username || ''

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
  try {
    const response = await userApi.updateProfile({
      username: settingsForm.value.username
    })
    // 更新本地用户数据
    if (response.data) {
      authStore.user = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
    }
    ElMessage.success('设置已保存')
  } catch (error) {
    console.error('保存设置失败:', error)
    ElMessage.error(error.response?.data?.detail || '保存设置失败')
  } finally {
    loading.value = false
  }
}

// 处理删除操作
const handleRemove = async (movieId) => {
  try {
    const currentTabKey = tabKeyMap[activeTab.value]
    if (!currentTabKey) {
      ElMessage.error('当前标签页不支持删除操作')
      return
    }

    const currentList = userStore.tabsData[currentTabKey] || []
    const currentItem = currentList.find(item => item.movie_id === movieId)
    const behaviorType = currentItem?.behavior_type || behaviorTypeMap[activeTab.value]

    const removed = await userStore.cancelBehavior(movieId, behaviorType)
    if (removed) {
      userStore.removeFromTab(currentTabKey, movieId)
      ElMessage.success('已删除')
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    console.error('删除失败:', error)
    ElMessage.error('删除失败')
  }
}

// 处理标记为已看
const handleMarkAsWatched = async (movieId) => {
  try {
    await userStore.trackBehavior(movieId, 'watch')
    // 添加到已看过列表
    const movie = userStore.tabsData.collects.find(item => item.movie_id === movieId)
    userStore.removeFromTab('collects', movieId)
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
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.03) 0%, rgba(255, 255, 255, 0.01) 100%);
  border-radius: 0 0 16px 16px;
  padding: 32px;
  border: 1px solid rgba(212, 175, 55, 0.05);
  border-top: none;
  min-height: 500px;
  box-shadow: inset 0 0 40px rgba(0, 0, 0, 0.2);
}

:deep(.custom-tabs .el-tabs__nav-wrap) {
  margin: 0;
  padding: 0 12px;
  border-bottom: 1px solid rgba(212, 175, 55, 0.16);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.02), rgba(255, 255, 255, 0));
}

:deep(.custom-tabs .el-tabs__nav-scroll) {
  padding: 8px 0 10px;
}

:deep(.custom-tabs .el-tabs__nav) {
  gap: 0;
  border: 1px solid rgba(212, 175, 55, 0.16);
  border-radius: 12px;
  overflow: hidden;
  background: rgba(14, 18, 26, 0.66);
}

:deep(.custom-tabs .el-tabs__item) {
  position: relative;
  height: 56px;
  line-height: 56px;
  padding: 0 30px !important;
  margin: 0 !important;
  color: #a7adb9;
  font-size: 1.02rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  border-right: 1px solid rgba(255, 255, 255, 0.08);
  background: transparent;
  transition: color var(--transition-base), background var(--transition-base), box-shadow var(--transition-base);
}

:deep(.custom-tabs .el-tabs__item:last-child) {
  border-right: none;
}

:deep(.custom-tabs .el-tabs__item:hover) {
  color: #d7dbe3;
  background: rgba(255, 255, 255, 0.03);
}

:deep(.custom-tabs .el-tabs__item.is-active) {
  color: #f4e4a6 !important;
  background:
    linear-gradient(180deg, rgba(212, 175, 55, 0.22) 0%, rgba(212, 175, 55, 0.1) 100%) !important;
  box-shadow: inset 0 -1px 0 rgba(255, 255, 255, 0.12);
}

:deep(.custom-tabs .el-tabs__active-bar) {
  height: 2px;
  border-radius: 2px;
  background: linear-gradient(90deg, #d4af37, #f4e4a6, #d4af37);
  box-shadow: 0 0 10px rgba(212, 175, 55, 0.6);
}

/* Content Sections */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 16px 24px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%);
  border-radius: 12px;
  border: 1px solid rgba(212, 175, 55, 0.1);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
}

.section-header h2 {
  margin: 0;
  font-size: 1.3rem;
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
  background: linear-gradient(135deg, var(--bg-card) 0%, rgba(37, 41, 50, 0.5) 100%);
  padding: 20px;
  border-radius: 16px;
  border: 1px solid rgba(212, 175, 55, 0.1);
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.2);
}

.movie-card-horizontal:hover {
  transform: translateY(-4px);
  border-color: var(--primary-gold);
  box-shadow: 0 8px 24px rgba(212, 175, 55, 0.25);
  background: linear-gradient(135deg, rgba(27, 30, 38, 0.8) 0%, rgba(37, 41, 50, 0.6) 100%);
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
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 28px;
}

.watchlist-item {
  cursor: pointer;
  transition: all 0.3s ease;
}

.watchlist-item:hover {
  transform: translateY(-6px);
}

.wl-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 14px;
  overflow: hidden;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #252932 0%, #1b1e26 100%);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
  transition: all 0.3s ease;
  border: 1px solid rgba(212, 175, 55, 0.05);
}

.wl-poster:hover {
  box-shadow: 0 12px 32px rgba(212, 175, 55, 0.2);
  border-color: rgba(212, 175, 55, 0.2);
}

.wl-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.watchlist-item:hover .wl-img {
  transform: scale(1.08);
}

.wl-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.8) 0%, rgba(0, 0, 0, 0.6) 100%);
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 20px;
  opacity: 0;
  transition: opacity 0.3s ease;
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
}

.watchlist-item:hover .wl-overlay {
  opacity: 1;
}

.wl-info h4 {
  margin: 0;
  font-size: 1rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}

.wl-year {
  font-size: 0.85rem;
  color: #9ca3af;
}

/* Favorites */
.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 28px;
}

.favorite-item {
  cursor: pointer;
  transition: all 0.3s ease;
}

.favorite-item:hover {
  transform: translateY(-6px);
}

.favorite-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 14px;
  overflow: hidden;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #252932 0%, #1b1e26 100%);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
  transition: all 0.3s ease;
  border: 1px solid rgba(212, 175, 55, 0.05);
}

.favorite-poster:hover {
  box-shadow: 0 12px 32px rgba(212, 175, 55, 0.2);
  border-color: rgba(212, 175, 55, 0.2);
  transform: scale(1.02);
}

.fav-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.favorite-item:hover .fav-img {
  transform: scale(1.08);
}

.favorite-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.8) 0%, rgba(0, 0, 0, 0.6) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  opacity: 0;
  transition: opacity 0.3s ease;
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
}

.favorite-item:hover .favorite-overlay {
  opacity: 1;
}

.favorite-info h4 {
  margin: 0;
  font-size: 1rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}

.favorite-year {
  font-size: 0.85rem;
  color: #9ca3af;
}

/* Watched */
.watched-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 28px;
}

.watched-item {
  cursor: pointer;
  transition: all 0.3s ease;
}

.watched-item:hover {
  transform: translateY(-6px);
}

.watched-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 14px;
  overflow: hidden;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #252932 0%, #1b1e26 100%);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
  transition: all 0.3s ease;
  border: 1px solid rgba(212, 175, 55, 0.05);
}

.watched-poster:hover {
  box-shadow: 0 12px 32px rgba(212, 175, 55, 0.2);
  border-color: rgba(212, 175, 55, 0.2);
  transform: scale(1.02);
}

.watched-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.watched-item:hover .watched-img {
  transform: scale(1.08);
}

.watched-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.8) 0%, rgba(0, 0, 0, 0.6) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  opacity: 0;
  transition: opacity 0.3s ease;
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
}

.watched-item:hover .watched-overlay {
  opacity: 1;
}

.watched-info h4 {
  margin: 0;
  font-size: 1rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}

.watched-year {
  font-size: 0.85rem;
  color: #9ca3af;
}

/* History - Grid Layout */
.history-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 28px;
}

.history-item {
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
}

.history-item:hover {
  transform: translateY(-8px);
}

.history-poster {
  position: relative;
  aspect-ratio: 2/3;
  border-radius: 16px;
  overflow: hidden;
  margin-bottom: 14px;
  background: linear-gradient(135deg, #252932 0%, #1b1e26 100%);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(212, 175, 55, 0.08);
}

.history-item:hover .history-poster {
  box-shadow: 0 16px 48px rgba(212, 175, 55, 0.25);
  border-color: rgba(212, 175, 55, 0.3);
  transform: scale(1.03);
}

.history-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.history-item:hover .history-img {
  transform: scale(1.1);
}

.history-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.85) 0%, rgba(0, 0, 0, 0.65) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  opacity: 0;
  transition: opacity 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.history-item:hover .history-overlay {
  opacity: 1;
}

.history-info h4 {
  margin: 0;
  font-size: 1.05rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 600;
}

.history-year {
  font-size: 0.85rem;
  color: #9ca3af;
}

/* Settings */
.settings-unified-card-wrap {
  max-width: 920px;
  margin: 0 auto;
}

.settings-unified-card {
  background: linear-gradient(145deg, rgba(28, 32, 40, 0.92) 0%, rgba(18, 22, 30, 0.9) 100%);
  border: 1px solid rgba(212, 175, 55, 0.12);
  border-radius: 20px;
  color: #fff;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
  overflow: hidden;
  transition: all 0.3s ease;
}

.settings-unified-card:hover {
  border-color: rgba(212, 175, 55, 0.28);
  box-shadow: 0 20px 44px rgba(212, 175, 55, 0.16);
}

.settings-panel :deep(.el-card__body) {
  padding: 0;
}

.settings-section {
  padding: 24px 28px;
}

.settings-divider {
  height: 1px;
  margin: 0 28px;
  background: linear-gradient(90deg, transparent 0%, rgba(212, 175, 55, 0.24) 50%, transparent 100%);
}

.card-header-row {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 700;
  font-size: 1.1rem;
  letter-spacing: 0.3px;
  margin-bottom: 16px;
}

.avatar-upload-section {
  display: flex;
  align-items: center;
  gap: 18px;
}

.current-avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  position: relative;
  cursor: pointer;
  border: 2px solid rgba(212, 175, 55, 0.28);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.32);
}

.upload-avatar-preview {
  width: 100%;
  height: 100%;
}

.avatar-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 4px;
  background: rgba(0, 0, 0, 0.56);
  color: #fff;
  opacity: 0;
  transition: opacity 0.25s ease;
  font-size: 12px;
}

.current-avatar:hover .avatar-overlay {
  opacity: 1;
}

.avatar-tips p {
  margin: 0;
  line-height: 1.65;
  color: #9ca3af;
  font-size: 0.88rem;
}

:deep(.el-form-item__label) {
  color: #9ca3af;
  font-weight: 600;
  letter-spacing: 0.3px;
  margin-bottom: 8px;
}

:deep(.el-input__wrapper) {
  background: linear-gradient(135deg, rgba(15, 16, 20, 0.9) 0%, rgba(15, 16, 20, 0.7) 100%);
  border: 1px solid rgba(212, 175, 55, 0.1);
  box-shadow: none;
  transition: all 0.3s ease;
  border-radius: 8px;
}

:deep(.el-input__wrapper:hover) {
  border-color: rgba(212, 175, 55, 0.2);
}

:deep(.el-input__inner) {
  color: #fff;
}

:deep(.el-input__inner:focus) {
  border-color: var(--primary-gold);
}

.avatar-upload-wrapper {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.avatar-uploader {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  border: 3px dashed rgba(212, 175, 55, 0.3);
  background: linear-gradient(135deg, rgba(30, 32, 40, 0.6) 0%, rgba(20, 22, 28, 0.4) 100%);
  cursor: pointer;
  transition: all 0.3s ease;
  overflow: hidden;
  position: relative;
}

.avatar-uploader:hover {
  border-color: var(--primary-gold);
  box-shadow: 0 0 20px rgba(212, 175, 55, 0.3);
  transform: scale(1.05);
}

.avatar-preview {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-uploader-icon {
  font-size: 32px;
  color: var(--primary-gold);
}

.avatar-upload-tip {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-left: 20px;
  padding: 12px 16px;
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.1) 0%, rgba(212, 175, 55, 0.05) 100%);
  border-radius: 12px;
  border: 1px solid rgba(212, 175, 55, 0.15);
}

.tip-text {
  font-size: 0.9rem;
  color: #fff;
  font-weight: 500;
}

.tip-size {
  font-size: 0.8rem;
  color: #9ca3af;
}

:deep(.el-upload) {
  width: 100%;
  height: 100%;
}

:deep(.el-upload__input) {
  display: none;
}

.security-list {
  padding: 4px 0 0;
}

.sec-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
}

.sec-item:last-child {
  border-bottom: none;
}

.sec-title {
  font-weight: 500;
  color: #fff;
  font-size: 1rem;
}

.sec-desc {
  font-size: 0.85rem;
  color: #9ca3af;
  margin-top: 6px;
}

.w-100 {
  min-width: 140px;
  margin-top: 8px;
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

  .settings-section {
    padding: 18px 16px;
  }

  .settings-divider {
    margin: 0 16px;
  }

  .avatar-upload-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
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

/* Password Dialog */
:deep(.password-dialog .el-dialog) {
  background: linear-gradient(135deg, rgba(30, 32, 40, 0.95) 0%, rgba(20, 22, 28, 0.95) 100%);
  border: 1px solid rgba(212, 175, 55, 0.2);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
}

:deep(.password-dialog .el-dialog__header) {
  border-bottom: 1px solid rgba(212, 175, 55, 0.1);
  padding: 24px 28px;
}

:deep(.password-dialog .el-dialog__title) {
  color: #fff;
  font-weight: 700;
  font-size: 1.2rem;
  letter-spacing: 0.3px;
}

:deep(.password-dialog .el-dialog__body) {
  padding: 28px;
}

:deep(.password-dialog .el-dialog__footer) {
  border-top: 1px solid rgba(212, 175, 55, 0.1);
  padding: 20px 28px;
}

:deep(.password-dialog .el-form-item__label) {
  color: #9ca3af;
  font-weight: 600;
}

:deep(.password-dialog .el-input__wrapper) {
  background: linear-gradient(135deg, rgba(15, 16, 20, 0.9) 0%, rgba(15, 16, 20, 0.7) 100%);
  border: 1px solid rgba(212, 175, 55, 0.1);
  border-radius: 8px;
}

:deep(.password-dialog .el-input__wrapper:hover) {
  border-color: rgba(212, 175, 55, 0.25);
}

:deep(.password-dialog .el-input__wrapper.is-focus) {
  border-color: var(--primary-gold);
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.1);
}

:deep(.password-dialog .el-input__inner) {
  color: #fff;
}

:deep(.password-dialog .el-input__inner::placeholder) {
  color: #6b7280;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* ==================== Profile Polish Overrides ==================== */
.cinema-profile {
  position: relative;
  isolation: isolate;
  background:
    radial-gradient(1200px 500px at 50% -5%, rgba(212, 175, 55, 0.22), transparent 70%),
    linear-gradient(180deg, #090b10 0%, #0d1016 40%, #0a0c12 100%);
}

.cinema-profile::before {
  content: '';
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: -1;
  background-image: radial-gradient(rgba(255, 255, 255, 0.035) 1px, transparent 1px);
  background-size: 3px 3px;
  opacity: 0.22;
}

.hero-section {
  min-height: 380px;
  display: flex;
  align-items: flex-end;
  border-bottom: 1px solid rgba(212, 175, 55, 0.12);
}

.hero-bg-image {
  filter: saturate(1.12) contrast(1.02) brightness(0.62);
  transform: scale(1.03);
}

.hero-bg-overlay {
  background:
    linear-gradient(180deg, rgba(5, 8, 14, 0.38) 0%, rgba(5, 8, 14, 0.82) 55%, rgba(5, 8, 14, 0.95) 100%);
}

.hero-content {
  width: 100%;
  padding-bottom: var(--space-2xl);
}

.user-identity {
  padding: var(--space-xl);
  border-radius: var(--radius-2xl);
  border: 1px solid rgba(212, 175, 55, 0.16);
  background: linear-gradient(140deg, rgba(16, 20, 30, 0.86) 0%, rgba(16, 20, 30, 0.66) 100%);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 10px 36px rgba(0, 0, 0, 0.42);
}

.user-name {
  letter-spacing: 0.02em;
  text-shadow: 0 6px 22px rgba(0, 0, 0, 0.45);
}

.quick-stats {
  margin-top: var(--space-lg);
  padding: var(--space-md);
  border-radius: var(--radius-xl);
  border: 1px solid rgba(212, 175, 55, 0.12);
  background: linear-gradient(145deg, rgba(13, 16, 24, 0.8), rgba(13, 16, 24, 0.58));
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--space-sm);
}

.stat-item {
  border-radius: var(--radius-lg);
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all var(--transition-base);
}

.stat-item:hover {
  border-color: rgba(212, 175, 55, 0.35);
  transform: translateY(-2px);
}

.tabs-wrapper {
  margin-top: var(--space-xl);
  border-radius: 22px;
  border: 1px solid rgba(212, 175, 55, 0.14);
  background: linear-gradient(170deg, rgba(18, 22, 30, 0.88), rgba(12, 14, 22, 0.8));
  box-shadow: 0 14px 44px rgba(0, 0, 0, 0.36);
  overflow: hidden;
}

:deep(.custom-tabs .el-tabs__header) {
  margin: 0;
  background:
    linear-gradient(90deg, rgba(212, 175, 55, 0.06), rgba(212, 175, 55, 0.02), rgba(212, 175, 55, 0.06));
}

:deep(.custom-tabs .el-tabs__nav-wrap::after) {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.25), transparent);
}

:deep(.custom-tabs .el-tabs__item) {
  font-size: 1rem;
  letter-spacing: 0.01em;
}

.tab-panel {
  border-top: 1px solid rgba(255, 255, 255, 0.03);
}

.movie-card-horizontal,
.watchlist-item,
.favorite-item,
.watched-item,
.history-item {
  will-change: transform;
}

.wl-info h4,
.favorite-info h4,
.watched-info h4,
.history-info h4 {
  margin-bottom: 4px;
}

.settings-unified-card {
  background: linear-gradient(160deg, rgba(20, 24, 34, 0.94) 0%, rgba(13, 16, 24, 0.9) 100%);
}

:deep(.el-empty) {
  border: 1px dashed rgba(212, 175, 55, 0.16);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.01);
}

@media (max-width: 992px) {
  .quick-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .hero-section {
    min-height: 320px;
  }

  .user-identity {
    width: 100%;
    padding: var(--space-lg);
  }

  .tabs-wrapper {
    border-radius: 16px;
  }

  :deep(.custom-tabs .el-tabs__item) {
    height: 54px;
    line-height: 54px;
    padding: 0 18px !important;
  }
}

/* ==================== Tabs Fusion Refinement ==================== */
.tabs-wrapper {
  padding: 10px 10px 0;
}

:deep(.custom-tabs .el-tabs__header) {
  margin-bottom: 0;
  background: transparent;
}

:deep(.custom-tabs .el-tabs__nav-wrap) {
  border-bottom: none;
  padding: 0;
  background: transparent;
}

:deep(.custom-tabs .el-tabs__nav-scroll) {
  padding: 0;
}

:deep(.custom-tabs .el-tabs__nav) {
  border-radius: 14px 14px 0 0;
  border: 1px solid rgba(212, 175, 55, 0.14);
  border-bottom: none;
  background: linear-gradient(180deg, rgba(17, 21, 30, 0.9) 0%, rgba(14, 18, 26, 0.78) 100%);
}

:deep(.custom-tabs .el-tabs__item) {
  border-right-color: rgba(255, 255, 255, 0.06);
}

:deep(.custom-tabs .el-tabs__item.is-active) {
  box-shadow: inset 0 -1px 0 rgba(212, 175, 55, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}

:deep(.custom-tabs .el-tabs__content) {
  margin-top: 0;
  border-top: 1px solid rgba(212, 175, 55, 0.14);
  border-radius: 0 0 14px 14px;
  background: linear-gradient(180deg, rgba(14, 18, 26, 0.72) 0%, rgba(10, 13, 20, 0.52) 100%);
}

.tab-panel {
  border-top: none;
  padding-top: 28px;
}

/* ==================== Natural Hero Layout ==================== */
.cinema-profile .hero-content {
  display: block;
  padding-bottom: 28px;
}

.cinema-profile .user-identity {
  padding: 0;
  border: none;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
  backdrop-filter: none;
  -webkit-backdrop-filter: none;
}

.cinema-profile .quick-stats {
  margin-top: 18px;
  padding: 0;
  display: flex;
  gap: 0;
  align-items: flex-start;
  justify-content: flex-start;
  flex-wrap: wrap;
  background: transparent;
  border: none;
  border-radius: 0;
  box-shadow: none;
  backdrop-filter: none;
  -webkit-backdrop-filter: none;
}

.cinema-profile .stat-item {
  min-width: 84px;
  padding: 0 16px;
  text-align: left;
  border: none;
  border-radius: 0;
  background: transparent;
  transform: none !important;
}

.cinema-profile .stat-item:first-child {
  padding-left: 0;
}

.cinema-profile .stat-item + .stat-item {
  border-left: 1px solid rgba(255, 255, 255, 0.16);
}

.cinema-profile .stat-item:hover {
  border-color: rgba(255, 255, 255, 0.16);
}

.cinema-profile .stat-num {
  font-size: 2.1rem;
  line-height: 1;
  color: #f2f5f9;
  text-shadow: 0 3px 10px rgba(0, 0, 0, 0.35);
}

.cinema-profile .stat-desc {
  margin-top: 4px;
  letter-spacing: 0.03em;
  text-transform: none;
  color: rgba(232, 236, 243, 0.7);
}

@media (max-width: 768px) {
  .cinema-profile .quick-stats {
    width: 100%;
    gap: 10px 0;
  }

  .cinema-profile .stat-item {
    min-width: calc(50% - 1px);
    padding: 4px 12px;
  }

  .cinema-profile .stat-item:nth-child(odd) {
    padding-left: 0;
  }

  .cinema-profile .stat-item:nth-child(2n + 1) {
    border-left: none;
  }
}

/* ==================== Ratings Item Redesign ==================== */
.ratings-timeline .timeline-list {
  padding-left: 0;
}

.ratings-timeline .timeline-item {
  gap: 18px;
  margin-bottom: 22px;
}

.ratings-timeline .timeline-marker {
  padding-top: 34px;
}

.ratings-timeline .marker-dot {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #f4e4a6, #d4af37);
  box-shadow: 0 0 0 4px rgba(212, 175, 55, 0.15), 0 0 16px rgba(212, 175, 55, 0.35);
}

.ratings-timeline .marker-line {
  width: 2px;
  margin-top: 8px;
  background: linear-gradient(180deg, rgba(212, 175, 55, 0.45), rgba(212, 175, 55, 0.08));
}

.ratings-timeline .time-label {
  display: inline-flex;
  align-items: center;
  margin-bottom: 10px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  letter-spacing: 0.02em;
  color: rgba(230, 236, 244, 0.86);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.ratings-timeline .movie-card-horizontal {
  gap: 14px;
  align-items: stretch;
  padding: 14px;
  border-radius: 14px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: linear-gradient(140deg, rgba(15, 18, 26, 0.86), rgba(12, 15, 22, 0.62));
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.25);
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.ratings-timeline .movie-card-horizontal:hover {
  transform: translateY(-2px);
  border-color: rgba(212, 175, 55, 0.42);
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.3);
}

.ratings-timeline .mini-poster {
  width: 72px;
  height: 102px;
  border-radius: 10px;
  box-shadow: 0 6px 14px rgba(0, 0, 0, 0.28);
}

.ratings-timeline .movie-details {
  justify-content: center;
}

.ratings-timeline .movie-title {
  margin-bottom: 8px;
  font-size: 1.02rem;
  font-weight: 650;
}

.ratings-timeline .rating-display {
  margin-bottom: 8px;
}

.ratings-timeline .score-text {
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 0.88rem;
  font-weight: 700;
  color: #f2f6fa;
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.34), rgba(212, 175, 55, 0.14));
  border: 1px solid rgba(212, 175, 55, 0.28);
}

.ratings-timeline .short-comment {
  margin-top: 2px;
  font-size: 0.9rem;
  line-height: 1.5;
  color: rgba(230, 234, 241, 0.8);
}

.ratings-timeline .short-comment.muted {
  color: rgba(168, 176, 188, 0.72);
}

@media (max-width: 768px) {
  .ratings-timeline .timeline-item {
    gap: 12px;
  }

  .ratings-timeline .timeline-marker {
    padding-top: 30px;
  }

  .ratings-timeline .movie-card-horizontal {
    flex-direction: row;
    text-align: left;
    padding: 12px;
  }

  .ratings-timeline .mini-poster {
    width: 64px;
    height: 92px;
  }
}

/* ==================== Settings Flat Layout ==================== */
.settings-unified-card-wrap {
  max-width: 920px;
  margin: 0 auto;
}

.settings-flow {
  background: transparent;
  border: none;
  border-radius: 0;
  box-shadow: none;
}

.settings-panel .settings-section {
  padding: 20px 0;
}

.settings-panel .settings-section:first-child {
  padding-top: 4px;
}

.settings-panel .settings-divider {
  margin: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.22), transparent);
}

.settings-panel .card-header-row {
  margin-bottom: 14px;
  font-size: 1.26rem;
}

.settings-panel .avatar-upload-section {
  gap: 24px;
  align-items: center;
}

.settings-panel .current-avatar {
  border: 1px solid rgba(212, 175, 55, 0.3);
  box-shadow: 0 0 0 4px rgba(212, 175, 55, 0.08), 0 8px 18px rgba(0, 0, 0, 0.28);
}

.settings-panel .avatar-tips p {
  font-size: 0.95rem;
}

.settings-panel .security-list {
  padding-top: 0;
}

.settings-panel .sec-item {
  padding: 10px 0 0;
  border-bottom: none;
}

.settings-panel .sec-title {
  margin-bottom: 6px;
}

@media (max-width: 768px) {
  .settings-panel .settings-section {
    padding: 14px 0;
  }

  .settings-panel .card-header-row {
    font-size: 1.08rem;
  }

  .settings-panel .avatar-upload-section {
    gap: 12px;
    align-items: flex-start;
  }
}
</style>
