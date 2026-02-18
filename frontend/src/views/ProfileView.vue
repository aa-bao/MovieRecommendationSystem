<template>
  <div class="profile-view">
    <div class="container">
      <!-- User Info Card -->
      <el-card class="user-card">
        <div class="user-info">
          <el-avatar :size="80" :src="getImageUrl(authStore.user?.avatar)">
            {{ authStore.user?.username?.charAt(0).toUpperCase() }}
          </el-avatar>
          <div class="user-details">
            <h2>{{ authStore.user?.username }}</h2>
            <p class="join-date" v-if="authStore.user?.create_time">
              加入时间: {{ formatDate(authStore.user.create_time) }}
            </p>
          </div>
        </div>

        <div class="user-stats" v-if="userStore.stats">
          <el-statistic title="浏览" :value="userStore.stats.total_browses" />
          <el-statistic title="点击" :value="userStore.stats.total_clicks" />
          <el-statistic title="观看" :value="userStore.stats.total_watches" />
          <el-statistic title="收藏" :value="userStore.stats.total_collects" />
        </div>
      </el-card>

      <!-- Tabs -->
      <el-card class="tabs-card">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange">
          <!-- My Ratings -->
          <el-tab-pane label="我的评分" name="ratings">
            <div v-if="userStore.myRatings.length > 0" class="ratings-grid">
              <div
                v-for="rating in userStore.myRatings"
                :key="rating.id"
                class="rating-card"
                @click="viewMovie(rating.movie_id)"
              >
                <el-image
                  :src="getImageUrl(rating.movie_poster)"
                  class="rating-poster"
                  fit="cover"
                >
                  <template #error>
                    <div class="image-slot">
                      <el-icon><Picture /></el-icon>
                    </div>
                  </template>
                </el-image>
                <div class="rating-info">
                  <div class="rating-movie-title">
                    {{ rating.movie_title || '未知电影' }}
                  </div>
                  <div class="rating-stars">
                    <el-rate
                      v-model="rating.rating"
                      disabled
                      show-score
                      score-template="{value}"
                      :colors="['#d4af37', '#d4af37', '#d4af37']"
                    />
                  </div>
                  <div v-if="rating.comment" class="rating-comment">
                    {{ rating.comment }}
                  </div>
                  <div class="rating-action">
                    <el-button type="primary" link size="small">
                      查看详情
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无评分记录" />
          </el-tab-pane>

          <!-- Browse History -->
          <el-tab-pane label="浏览历史" name="history">
            <div v-if="userStore.behaviors && userStore.behaviors.length > 0" class="history-grid">
              <div
                v-for="behavior in userStore.behaviors"
                :key="behavior.id"
                class="history-movie-card"
                @click="viewMovie(behavior.movie_id)"
              >
                <el-image
                  :src="getImageUrl(behavior.movie?.poster_image)"
                  class="history-poster"
                  fit="cover"
                >
                  <template #error>
                    <div class="image-slot">
                      <el-icon><Picture /></el-icon>
                    </div>
                  </template>
                </el-image>
                <div class="history-movie-info">
                  <div class="history-movie-title">
                    {{ behavior.movie?.title_cn || behavior.movie?.title_en || '未知电影' }}
                  </div>
                  <div class="history-movie-time">
                    {{ formatDateTime(behavior.create_time) }}
                  </div>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无浏览历史" />
          </el-tab-pane>

          <!-- Settings -->
          <el-tab-pane label="个人设置" name="settings">
            <div class="settings-container">
              <div class="settings-section">
                <h3>基本信息</h3>
                <el-form :model="settingsForm" label-width="100px" style="max-width: 600px">
                  <el-form-item label="当前头像">
                    <div class="avatar-edit-container">
                      <el-upload class="avatar-uploader" action="#" :auto-upload="false" :show-file-list="false"
                        :on-change="handleAvatarChange">
                        <div v-if="avatarPreview || authStore.user?.avatar" class="avatar-wrapper">
                          <el-avatar :size="100" :src="avatarPreview || getImageUrl(authStore.user?.avatar)"
                            shape="square" />
                          <div class="avatar-mask">
                            <el-icon>
                              <Upload />
                            </el-icon>
                            <span>更换头像</span>
                          </div>
                        </div>
                        <el-icon v-else class="avatar-uploader-icon">
                          <Plus />
                        </el-icon>
                      </el-upload>
                      <div class="avatar-tip">点击图片更换头像，支持 jpg/png/webp，不超过 2MB</div>
                    </div>
                  </el-form-item>
                  <el-form-item label="用户名">
                    <el-input v-model="settingsForm.username" placeholder="请输入用户名" />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" @click="saveSettings" :loading="userStore.loading">
                      保存资料
                    </el-button>
                  </el-form-item>
                </el-form>
              </div>

              <el-divider />

              <div class="settings-section">
                <h3>修改密码</h3>
                <el-form :model="passwordForm" label-width="100px" style="max-width: 600px">
                  <el-form-item label="旧密码">
                    <el-input v-model="passwordForm.old_password" type="password" show-password />
                  </el-form-item>
                  <el-form-item label="新密码">
                    <el-input v-model="passwordForm.new_password" type="password" show-password />
                  </el-form-item>
                  <el-form-item>
                    <el-button type="warning" @click="changePassword" :loading="userStore.loading">
                      修改密码
                    </el-button>
                  </el-form-item>
                </el-form>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Upload, Picture } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../store/auth'
import { useUserStore } from '../store/user'
import { useImageUrl } from '../composables/useImageUrl'

const { getImageUrl } = useImageUrl()
const router = useRouter()
const authStore = useAuthStore()
const userStore = useUserStore()

const activeTab = ref('ratings')

const settingsForm = ref({
  username: authStore.user?.username || ''
})

const passwordForm = ref({
  old_password: '',
  new_password: ''
})

const avatarFile = ref(null)
const avatarPreview = ref('')

onMounted(async () => {
  // Fetch user data
  await Promise.all([
    userStore.fetchMyRatings(),
    userStore.fetchStats(),
    fetchHistory()
  ])
})

const fetchHistory = async () => {
  await userStore.fetchBehaviors('browse')
}

const handleTabChange = (tabName) => {
  if (tabName === 'history' && (!userStore.behaviors || userStore.behaviors.length === 0)) {
    fetchHistory()
  }
}

const viewMovie = (movieId) => {
  router.push(`/movies/${movieId}`)
}

const handleAvatarChange = (file) => {
  const isLt2M = file.raw.size / 1024 / 1024 < 2
  if (!isLt2M) {
    ElMessage.error('头像大小不能超过 2MB!')
    return false
  }
  avatarFile.value = file.raw
  avatarPreview.value = URL.createObjectURL(file.raw)
}

const saveSettings = async () => {
  try {
    // 1. If avatar changed, upload it first
    if (avatarFile.value) {
      await userStore.uploadAvatar(avatarFile.value)
      avatarFile.value = null
      avatarPreview.value = ''
    }

    // 2. Update profile (username)
    const success = await userStore.updateProfile({
      username: settingsForm.value.username
    })

    if (success) {
      ElMessage.success('个人资料已更新')
    }
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const changePassword = async () => {
  if (!passwordForm.value.old_password || !passwordForm.value.new_password) {
    ElMessage.warning('请填写完整密码信息')
    return
  }

  const success = await userStore.updatePassword({
    old_password: passwordForm.value.old_password,
    new_password: passwordForm.value.new_password
  })

  if (success) {
    ElMessage.success('密码修改成功')
    passwordForm.value = {
      old_password: '',
      new_password: ''
    }
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })
}

const formatDateTime = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// Removed unused functions: getBehaviorLabel, getBehaviorTagType
</script>

<style scoped>
.profile-view {
  min-height: calc(100vh - 80px);
  padding: var(--space-2xl) var(--space-xl);
  padding-top: calc(var(--space-2xl) + 80px); /* 为导航栏留出空间 */
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

/* ==================== 用户卡片 ==================== */
.user-card {
  margin-bottom: var(--space-2xl);
  border: 1px solid var(--gold-dark);
  background: var(--cinema-gray);
  box-shadow: var(--shadow-card), var(--shadow-glow);
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--space-xl);
  margin-bottom: var(--space-xl);
}

.user-info :deep(.el-avatar) {
  background: var(--gradient-gold) !important;
  font-size: var(--text-3xl);
  font-weight: 700;
  box-shadow: var(--glow-gold);
  border: 2px solid var(--gold-primary);
}

.user-details h2 {
  font-family: var(--font-display);
  margin: 0 0 var(--space-sm) 0;
  font-size: var(--text-3xl);
  color: var(--text-gold);
}

.join-date {
  margin: 0;
  color: var(--text-muted);
  font-size: var(--text-sm);
}

.user-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: var(--space-xl);
  padding-top: var(--space-lg);
  border-top: 1px solid var(--cinema-silver);
}

.user-stats :deep(.el-statistic__head) {
  color: var(--text-secondary);
  font-weight: 500;
}

.user-stats :deep(.el-statistic__content) {
  color: var(--text-gold);
  font-size: var(--text-3xl);
  font-weight: 700;
}

/* ==================== 标签页卡片 ==================== */
.tabs-card {
  margin-bottom: var(--space-2xl);
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

:deep(.el-tabs__item) {
  color: var(--text-secondary);
  font-size: var(--text-lg);
  font-weight: 500;
}

:deep(.el-tabs__item:hover) {
  color: var(--text-gold);
}

:deep(.el-tabs__item.is-active) {
  color: var(--text-gold);
  font-weight: 600;
}

:deep(.el-tabs__active-bar) {
  background: var(--gradient-gold);
}

/* ==================== 评分卡片 ==================== */
.ratings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: var(--space-xl);
}

.rating-card {
  display: flex;
  gap: var(--space-lg);
  padding: var(--space-lg);
  background: var(--cinema-charcoal);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
}

.rating-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-card), var(--glow-gold);
  border-color: var(--gold-primary);
}

.rating-poster {
  width: 100px;
  height: 150px;
  border-radius: var(--radius-md);
  flex-shrink: 0;
  background: var(--cinema-dark);
}

.rating-poster .image-slot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  background: var(--cinema-dark);
  color: var(--text-muted);
  font-size: 32px;
}

.rating-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
  min-width: 0;
}

.rating-movie-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.4;
}

.rating-stars {
  display: flex;
  align-items: center;
}

.rating-stars :deep(.el-rate) {
  display: flex;
  align-items: center;
}

.rating-stars :deep(.el-rate__text) {
  color: var(--text-gold) !important;
  font-weight: 600;
  margin-left: var(--space-xs);
}

.rating-comment {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.5;
  flex: 1;
}

.rating-action {
  margin-top: auto;
}

/* ==================== 推荐 ==================== */
.recommendations-header {
  margin-bottom: var(--space-lg);
}

/* ==================== 历史记录 ==================== */
.history-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: var(--space-lg);
}

.history-movie-card {
  cursor: pointer;
  border-radius: var(--radius-md);
  overflow: hidden;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
  background: var(--cinema-charcoal);
  border: 1px solid var(--cinema-silver);
}

.history-movie-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-card), var(--glow-gold);
  border-color: var(--gold-primary);
}

.history-poster {
  width: 100%;
  aspect-ratio: 2/3;
  background: var(--cinema-dark);
}

.history-poster .image-slot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  background: var(--cinema-dark);
  color: var(--text-muted);
  font-size: 48px;
}

.history-movie-info {
  padding: var(--space-md);
}

.history-movie-title {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-sm);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-movie-time {
  font-size: var(--text-sm);
  color: var(--text-muted);
}

/* ==================== 设置表单 ==================== */
.settings-container {
  padding: var(--space-lg);
}

.settings-section {
  margin-bottom: var(--space-xl);
}

.settings-section h3 {
  color: var(--text-gold);
  margin-bottom: var(--space-xl);
  font-family: var(--font-display);
}

:deep(.el-form-item__label) {
  color: var(--text-primary);
  font-weight: 500;
}

:deep(.el-divider) {
  border-color: var(--cinema-silver);
  margin: var(--space-2xl) 0;
}

.avatar-uploader :deep(.el-upload) {
  border: 1px dashed var(--cinema-silver);
  border-radius: var(--radius-md);
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--transition-base);
}

.avatar-uploader :deep(.el-upload:hover) {
  border-color: var(--gold-primary);
}

.avatar-edit-container {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.avatar-wrapper {
  position: relative;
  width: 100px;
  height: 100px;
  overflow: hidden;
  border-radius: var(--radius-md);
}

.avatar-mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff;
  opacity: 0;
  transition: opacity 0.3s;
  gap: 4px;
}

.avatar-wrapper:hover .avatar-mask {
  opacity: 1;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: var(--text-secondary);
  width: 100px;
  height: 100px;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-tip {
  font-size: var(--text-xs);
  color: var(--text-muted);
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .profile-view {
    padding: var(--space-lg) var(--space-md);
  }

  .user-info {
    flex-direction: column;
    text-align: center;
  }

  .user-stats {
    grid-template-columns: repeat(2, 1fr);
  }

  .ratings-grid {
    grid-template-columns: 1fr;
  }

  .rating-card {
    flex-direction: column;
  }

  .rating-poster {
    width: 100%;
    height: 200px;
  }

  .history-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
