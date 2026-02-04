<template>
  <div class="movie-detail-view">
    <div class="container" v-if="movie">
      <!-- Movie Info Card -->
      <el-card class="movie-info-card">
        <el-row :gutter="32">
          <el-col :xs="24" :sm="8" :md="6">
            <div class="movie-cover">
              <img v-if="movie.poster_image || movie.banner_image" :src="coverImage" :alt="displayTitle" />
              <div v-else class="no-cover">
                <el-icon :size="80">
                  <Picture />
                </el-icon>
              </div>
            </div>
          </el-col>

          <el-col :xs="24" :sm="16" :md="18">
            <div class="movie-details">
              <h1 class="movie-title">{{ displayTitle }}</h1>

              <div class="movie-meta">
                <el-tag v-if="movie.avg_rating > 0" type="warning" effect="dark" size="large">
                  <div class="rating-tag-content">
                    <el-icon>
                      <Star />
                    </el-icon>
                    <span>{{ movie.avg_rating.toFixed(1) }}</span>
                  </div>
                </el-tag>

                <el-tag v-if="userRating > 0" type="success" effect="plain" size="large">
                  <div class="rating-tag-content">
                    <el-icon>
                      <Star />
                    </el-icon>
                    <span>我的评分: {{ userRating }}</span>
                  </div>
                </el-tag>

                <el-tag v-if="movie.release_year" type="info" size="large">
                  {{ movie.release_year }}
                </el-tag>
              </div>

              <!-- 图片上传按钮 -->
              <!-- <div class="image-actions" v-if="authStore.isAuthenticated">
                <el-button type="primary" :icon="Upload" @click="showUploadDialog = true" plain>
                  上传/更换图片
                </el-button>
              </div> -->

              <div class="movie-info-item" v-if="movie.director">
                <strong>导演:</strong> {{ movie.director }}
              </div>

              <div class="movie-info-item" v-if="movie.actors">
                <strong>主演:</strong> {{ movie.actors }}
              </div>

              <div class="movie-categories" v-if="movie.categories && movie.categories.length > 0">
                <el-tag v-for="category in movie.categories" :key="category" type="success" effect="plain"
                  class="category-tag">
                  {{ category }}
                </el-tag>
              </div>

              <div class="movie-description" v-if="movie.description">
                {{ movie.description }}
              </div>

              <!-- Action Buttons -->
              <div class="movie-actions">
                <el-button :type="isCollected ? 'warning' : 'default'" :icon="Star" @click="handleCollect"
                  :plain="!isCollected">
                  {{ isCollected ? '已收藏' : '收藏' }}
                </el-button>
                <el-button :type="isWatched ? 'success' : 'default'" :icon="VideoPlay" @click="handleWatch"
                  :plain="!isWatched">
                  {{ isWatched ? '已观看' : '标记为已观看' }}
                </el-button>
              </div>
            </div>
          </el-col>
        </el-row>
      </el-card>

      <!-- 图片上传对话框 -->
      <!-- <ImageUpload
      v-model="showUploadDialog"
      :movie="movie"
      @success="handleUploadSuccess"
    /> -->

      <!-- Comments Section -->
      <div v-if="authStore.isAuthenticated">
        <!-- My Rating Section -->
        <div class="my-rating-section">
          <h3>我的评分</h3>
          <el-rate v-model="userRating" :max="5" show-text :disabled="isRated" :texts="['差', '较差', '一般', '推荐', '力荐']"
            :colors="['#d4af37', '#d4af37', '#d4af37']" void-color="#666666" @change="handleRatingChange" />
        </div>

        <el-divider />

        <CommentForm :movie-id="movie.id" @success="handleCommentSuccess" />

        <el-divider />

        <CommentList :comments="comments" />
      </div>
      <div v-else>
        <el-card class="login-prompt">
          <el-empty description="请先登录后查看评论和发表评价">
            <el-button type="primary" @click="$router.push('/auth')">
              去登录
            </el-button>
          </el-empty>
        </el-card>

        <el-divider />

        <CommentList :comments="comments" />
      </div>
    </div>

    <el-skeleton v-else animated :rows="10" />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { Picture, Star, VideoPlay, Upload } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { useMoviesStore } from '@/store/movies'
import { useUserStore } from '@/store/user'
import { ratingsApi } from '@/api/ratings'
import { commentsApi } from '@/api/comments'
import { behaviorApi } from '@/api/behavior'
import CommentForm from '@/components/CommentForm.vue'
import CommentList from '@/components/CommentList.vue'
import { useImageUrl } from '@/composables/useImageUrl'

const route = useRoute()
const authStore = useAuthStore()
const moviesStore = useMoviesStore()
const userStore = useUserStore()
const { getImageUrl } = useImageUrl()

const movie = computed(() => moviesStore.currentMovie)
const comments = ref([])
const userRating = ref(0)
const isRated = ref(false)
const isCollected = ref(false)
const isWatched = ref(false)

const displayTitle = computed(() => {
  return movie.value?.title_cn || movie.value?.title_en || '未知电影'
})

const coverImage = computed(() => {
  if (!movie.value) return ''
  return getImageUrl(movie.value.poster_image || movie.value.banner_image)
})

onMounted(async () => {
  const movieId = Number(route.params.id)
  if (isNaN(movieId)) {
    ElMessage.error('无效的电影ID')
    return
  }

  // Fetch movie detail
  await moviesStore.fetchMovieDetail(movieId)

  // Track browse behavior
  if (authStore.isAuthenticated) {
    // 仅在首次加载时记录一次浏览行为
    await userStore.trackBehavior(movieId, 'browse')
    await fetchUserRating(movieId)
    await fetchInteractionStatus(movieId)
  }

  // Fetch comments
  await fetchComments(movieId)
})

const fetchInteractionStatus = async (movieId) => {
  try {
    const response = await behaviorApi.getStatus(movieId)
    if (response.data) {
      isCollected.value = response.data.is_collected
      isWatched.value = response.data.is_watched
    }
  } catch (error) {
    console.error('Failed to fetch interaction status:', error)
  }
}

const fetchComments = async (movieId) => {
  try {
    const response = await commentsApi.getComments({ movie_id: movieId, page_size: 100 })
    if (response.data && response.data.items) {
      comments.value = response.data.items
    } else {
      comments.value = []
    }
  } catch (error) {
    console.error('Failed to fetch comments:', error)
    comments.value = []
  }
}

const fetchUserRating = async (movieId) => {
  try {
    const response = await ratingsApi.getMyMovieRating(movieId)
    if (response.data) {
      userRating.value = response.data.rating
      isRated.value = true
    } else {
      userRating.value = 0
      isRated.value = false
    }
  } catch (error) {
    console.error('Failed to fetch user rating:', error)
  }
}

const handleRatingChange = async (value) => {
  if (!movie.value) return

  // 如果已经评分过，直接禁止修改（配合UI的disabled）
  if (isRated.value) {
    return
  }

  // 如果用户取消评分（value 为 0），恢复之前的评分显示
  if (value === 0) {
    userRating.value = userRating.value || 0
    return
  }

  try {
    await ratingsApi.createRating({
      movie_id: movie.value.id,
      rating: value,
      comment: ""
    })
    ElMessage.success('评分成功')
    isRated.value = true
  } catch (error) {
    ElMessage.error('评分失败')
    // 失败时恢复之前的评分
    await fetchUserRating(movie.value.id)
  }
}

const handleCollect = async () => {
  if (!movie.value) return

  // 如果已经收藏，则取消收藏
  if (isCollected.value) {
    await userStore.cancelBehavior(movie.value.id, 'collect')
    ElMessage.info('已取消收藏')
    isCollected.value = false
    return
  }

  await userStore.trackBehavior(movie.value.id, 'collect')
  ElMessage.success('已收藏')
  isCollected.value = true
}

const handleWatch = async () => {
  if (!movie.value) return

  if (isWatched.value) {
    ElMessage.info('您已观看该电影')
    return
  }

  await userStore.trackBehavior(movie.value.id, 'watch')
  ElMessage.success('已标记为已观看')
  isWatched.value = true
}

const handleCommentSuccess = async () => {
  if (!movie.value) return
  await fetchComments(movie.value.id)
}
</script>

<style scoped>
.movie-detail-view {
  min-height: calc(100vh - 80px);
  padding: var(--space-2xl) var(--space-xl);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

/* ==================== 电影信息卡片 ==================== */
.movie-info-card {
  margin-bottom: var(--space-2xl);
  border: 1px solid var(--gold-dark);
  background: var(--cinema-gray);
  box-shadow: var(--shadow-card), var(--shadow-glow);
}

.movie-cover {
  position: relative;
  width: 100%;
  padding-top: 150%;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--cinema-charcoal);
  box-shadow: var(--shadow-card);
}

.movie-cover img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.movie-cover:hover img {
  transform: scale(1.05);
}

.no-cover {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--cinema-silver) 0%, var(--cinema-charcoal) 100%);
  color: var(--gold-muted);
}

/* ==================== 电影详情 ==================== */
.movie-details {
  padding: var(--space-lg) 0;
}

.movie-title {
  font-family: var(--font-display);
  font-size: var(--text-5xl);
  font-weight: 700;
  margin: 0 0 var(--space-lg) 0;
  color: var(--text-gold);
  text-shadow: 0 2px 10px rgba(212, 175, 55, 0.2);
  line-height: 1.2;
}

.movie-meta {
  display: flex;
  gap: var(--space-md);
  margin-bottom: var(--space-lg);
  flex-wrap: wrap;
}

.movie-meta :deep(.el-tag) {
  font-size: var(--text-lg);
  padding: var(--space-sm) var(--space-md);
  border: 1px solid var(--gold-dark);
}

.rating-tag-content {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
}

.movie-info-item {
  margin-bottom: var(--space-md);
  color: var(--text-secondary);
  font-size: var(--text-base);
  line-height: 1.8;
}

.movie-info-item strong {
  color: var(--text-primary);
  margin-right: var(--space-sm);
  font-weight: 600;
}

.movie-categories {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-sm);
  margin: var(--space-lg) 0;
}

.category-tag {
  cursor: pointer;
  transition: all var(--transition-base);
}

.category-tag:hover {
  transform: translateY(-2px);
  box-shadow: var(--glow-gold);
}

.movie-description {
  margin: var(--space-lg) 0;
  line-height: 1.8;
  color: var(--text-secondary);
  font-size: var(--text-base);
  padding: var(--space-lg);
  background: var(--cinema-dark);
  border-left: 3px solid var(--gold-primary);
  border-radius: 0 var(--radius-md) var(--radius-md) 0;
}

.movie-actions {
  display: flex;
  gap: var(--space-md);
  margin-top: var(--space-xl);
  flex-wrap: wrap;
}

.movie-actions :deep(.el-button) {
  padding: var(--space-md) var(--space-lg);
  font-weight: 600;
}

.login-prompt {
  margin-bottom: var(--space-2xl);
  text-align: center;
}

/* ==================== 分割线 ==================== */
:deep(.el-divider) {
  border-color: var(--cinema-silver);
  margin: var(--space-2xl) 0;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .movie-detail-view {
    padding: var(--space-lg) var(--space-md);
  }

  .movie-title {
    font-size: var(--text-3xl);
  }

  .movie-details {
    padding: var(--space-md) 0;
  }
}

.my-rating-section {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  margin-bottom: var(--space-lg);
  padding: var(--space-lg);
  background: var(--cinema-dark);
  border: 1px solid var(--gold-dark);
  border-radius: var(--radius-lg);
}

.my-rating-section h3 {
  margin: 0;
  color: var(--text-gold);
  font-family: var(--font-display);
}

.my-rating-section :deep(.el-rate__text) {
  color: var(--gold-primary) !important;
}
</style>
