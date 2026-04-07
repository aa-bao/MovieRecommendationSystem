<template>
  <div class="movie-detail-view">
    <div class="container" v-if="movie">
      <div class="movie-header">
        <!-- 标题和年份 -->
        <div class="movie-title-section">
          <h1 class="movie-title">
            {{ displayTitle }}
            <span v-if="movie.release_year" class="movie-year">({{ movie.release_year }})</span>
          </h1>
        </div>

        <!-- 主内容布局：左侧海报+详细信息框，右侧评分 -->
        <div class="movie-main-layout">
          <!-- 左侧：海报和详细信息在同一个框中 -->
          <div class="poster-info-card">
            <!-- 海报 -->
            <div class="poster-section">
              <div class="movie-cover">
                <img v-if="movie.poster_image || movie.banner_image" :src="coverImage" :alt="displayTitle" />
                <div v-else class="no-cover">
                  <el-icon :size="100">
                    <Picture />
                  </el-icon>
                </div>
              </div>
            </div>

            <!-- 详细信息 -->
            <div class="info-section">
              <div class="info-list">
              <div class="info-item">
                <span class="info-label">导演</span>
                <span class="info-value">{{ movie.director || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">编剧</span>
                <span class="info-value">{{ movie.writer || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">主演</span>
                <span class="info-value">{{ movie.actors || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">类型</span>
                <div class="info-value tags-value">
                  <el-tag
                    v-for="category in movie.genres"
                    :key="category"
                    type="success"
                    effect="plain"
                    size="small"
                    class="category-tag-inline"
                  >
                    {{ category }}
                  </el-tag>
                  <span v-if="!movie.genres || movie.genres.length === 0">暂无信息</span>
                </div>
              </div>
              <div class="info-item">
                <span class="info-label">制片国家/地区</span>
                <span class="info-value">{{ movie.country || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">语言</span>
                <span class="info-value">{{ movie.language || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">上映日期</span>
                <span class="info-value">{{ movie.release_year || '暂无信息' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">片长</span>
                <span class="info-value">{{ movie.duration ? formatDuration(movie.duration) : '暂无信息' }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧：评分 -->
        <div class="rating-column">
            <div class="rating-section">
              <div class="rating-header">评分</div>
              <div class="rating-score">
                <span class="score-value">{{ movie.rating && movie.rating.average_rating > 0 ? movie.rating.average_rating.toFixed(2) : '-' }}</span>
              </div>
              <div class="rating-stars">
                <span v-for="i in 5" :key="i" class="star">
                  {{ i <= Math.round(movie.rating?.average_rating || 0) ? '★' : '☆' }}
                </span>
              </div>

              <!-- 评分分布 -->
              <div class="rating-distribution">
                <div class="distribution-row" v-for="star in 5" :key="star">
                  <span class="star-label">{{ 6 - star }}星</span>
                  <div class="bar-container">
                    <div class="bar-fill" :style="{ width: getRatingPercentage(6 - star) + '%' }"></div>
                  </div>
                  <span class="star-count">{{ getRatingCount(6 - star) }}%</span>
                </div>
              </div>

              <div class="rating-count">
                <span>{{ movie.rating?.rating_count || 0 }} 人评价</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 按钮区域 -->
        <div class="action-buttons">
          <el-button
            :type="isCollected ? 'warning' : 'default'"
            :icon="Star"
            @click="handleCollect"
            :plain="!isCollected"
            size="large"
            class="action-btn"
            :disabled="!authStore.isAuthenticated"
          >
            {{ isCollected ? '已想看' : '想看' }}
          </el-button>
          <el-button
            :type="isWatched ? 'success' : 'default'"
            :icon="VideoPlay"
            @click="handleWatch"
            :plain="!isWatched"
            size="large"
            class="action-btn"
            :disabled="!authStore.isAuthenticated"
          >
            {{ isWatched ? '已看过' : '看过' }}
          </el-button>
          <el-button
            :type="isFavorited ? 'primary' : 'default'"
            :icon="StarFilled"
            @click="handleFavorite"
            :plain="!isFavorited"
            size="large"
            class="action-btn"
            :disabled="!authStore.isAuthenticated"
          >
            {{ isFavorited ? '已收藏' : '收藏' }}
          </el-button>
          <el-button
            type="primary"
            :icon="ChatDotRound"
            @click="showCommentDialog = true"
            size="large"
            class="action-btn"
            :disabled="!authStore.isAuthenticated"
          >
            我要写短评
          </el-button>
          <div class="video-links">
            <el-button
              v-for="video in videoUrls"
              :key="video.platform"
              :type="getPlatformType(video.platform)"
              size="large"
              class="video-link-btn"
              @click="openVideoLink(video.url)"
            >
              <span class="platform-icon">
                <img :src="getPlatformIcon(video.platform)" :alt="getPlatformName(video.platform)" class="platform-svg-icon" />
              </span>
              {{ getPlatformName(video.platform) }}
            </el-button>
            <span v-if="videoUrls.length === 0" class="no-video-link">
              暂无播放链接
            </span>
          </div>
         
        </div>
      </div>

      <!-- 剧情简介 -->
      <div class="section-card synopsis-section" v-if="movie.description">
        <h2 class="section-title">剧情简介</h2>
        <p class="synopsis-text">{{ movie.description }}</p>
      </div>

      <!-- 评论区 -->
      <div class="section-card comments-section">
        <div class="comments-toolbar">
          <h2 class="section-title">短评 ({{ commentsPagination.total }})</h2>
          <div class="comments-filters">
            <el-select v-model="commentsQuery.rating_filter" placeholder="评分筛选" clearable @change="handleCommentsFilterChange">
              <el-option v-for="score in [5, 4, 3, 2, 1]" :key="score" :label="`${score}分`" :value="score" />
            </el-select>
            <el-select v-model="commentsQuery.sort_by" @change="handleCommentsFilterChange">
              <el-option label="最新发布" value="timestamp" />
              <el-option label="评分优先" value="rating" />
              <el-option label="点赞优先" value="like_count" />
            </el-select>
          </div>
        </div>
        <!-- 评论列表 -->
        <div class="comments-list" v-if="comments.length > 0">
          <div class="comment-item" v-for="comment in comments" :key="comment.id">
            <div class="comment-header">
              <div class="user-info">
                <div class="username">{{ comment.username || '匿名用户' }}</div>
                <div class="comment-time">{{ formatCommentTime(comment.timestamp) }}</div>
              </div>
              <div class="comment-tags">
                <el-tag v-if="comment.is_watched" type="success" size="small">看过</el-tag>
                <el-tag v-if="comment.is_collected" type="warning" size="small">想看</el-tag>
              </div>
            </div>
            <div class="comment-content">
              <div class="rating-stars">
                <span v-for="i in 5" :key="i" class="star">
                  {{ i <= Math.round(comment.rating) ? '★' : '☆' }}
                </span>
                <span class="rating-score">{{ comment.rating }}分</span>
              </div>
              <p class="comment-text" v-if="comment.comment">{{ comment.comment }}</p>
            </div>
            <div class="comment-footer">
              <el-button
                link
                size="small"
                @click="handleLikeComment(comment.id)"
                :icon="comment.liked ? StarFilled : Star"
              >
                {{ comment.like_count }}
              </el-button>
            </div>
          </div>
        </div>
        <!-- 暂无评论 -->
        <div class="no-comments" v-else>
          <el-empty description="暂无评论，快来抢沙发吧！" />
        </div>
        <div class="comments-pagination" v-if="commentsPagination.total > commentsPagination.page_size">
          <el-pagination
            v-model:current-page="commentsPagination.page"
            :page-size="commentsPagination.page_size"
            layout="prev, pager, next"
            :total="commentsPagination.total"
            @current-change="handleCommentsPageChange"
          />
        </div>
      </div>

      <!-- 评论弹窗 -->
      <el-dialog
        v-model="showCommentDialog"
        title="写短评"
        width="600px"
        @closed="resetCommentForm"
      >
        <el-form :model="commentForm" label-width="80px">
          <!-- 看过/想看标签选择 -->
          <el-form-item label="状态">
            <el-radio-group v-model="commentForm.status">
              <el-radio value="watched">看过</el-radio>
              <el-radio value="collected">想看</el-radio>
            </el-radio-group>
          </el-form-item>

          <!-- 评分 -->
          <el-form-item label="评分">
            <div class="rating-stars-input">
              <span v-for="i in 5" :key="i" class="star-input"
                    :class="{ active: i <= commentForm.rating }"
                    @click="commentForm.rating = i">
                {{ i <= commentForm.rating ? '★' : '☆' }}
              </span>
              <span class="rating-value-input">{{ commentForm.rating }}分</span>
            </div>
          </el-form-item>

          <!-- 评论内容 -->
          <el-form-item label="短评">
            <el-input
              v-model="commentForm.comment"
              type="textarea"
              :rows="4"
              placeholder="分享你的想法..."
              maxlength="500"
              show-word-limit
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showCommentDialog = false">取消</el-button>
          <el-button type="primary" @click="handleSubmitComment" :loading="submittingComment">
            发表
          </el-button>
        </template>
      </el-dialog>

    </div>

    <el-skeleton v-else animated :rows="10" />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { Picture, Star, StarFilled, VideoPlay, ChatDotRound } from '@element-plus/icons-vue'
import { ElMessage, ElEmpty } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import { useMoviesStore } from '@/store/movies'
import { useUserStore } from '@/store/user'
import { ratingsApi } from '@/api/ratings'
import { behaviorApi } from '@/api/behavior'
import { useImageUrl } from '@/composables/useImageUrl'

const route = useRoute()
const authStore = useAuthStore()
const moviesStore = useMoviesStore()
const userStore = useUserStore()
const { getImageUrl } = useImageUrl()

const movie = computed(() => moviesStore.currentMovie)

// 计算属性：统一处理视频URL数据，确保platform和name一致
const videoUrls = computed(() => {
  const urls = []

  // 处理新格式（video_urls字段）
  if (movie.value?.video_urls && Array.isArray(movie.value.video_urls) && movie.value.video_urls.length > 0) {
    return movie.value.video_urls.map(video => ({
      ...video,
      name: getPlatformName(video.platform)  // 强制使用平台类型对应的名称
    }))
  }

  return urls
})
const userRating = ref(0)
const isRated = ref(false)
const isCollected = ref(false)
const isWatched = ref(false)
const isFavorited = ref(false)
const showCommentDialog = ref(false)
const submittingComment = ref(false)
const comments = ref([])
const commentsPagination = ref({
  page: 1,
  page_size: 15,
  total: 0
})
const commentsQuery = ref({
  rating_filter: null,
  sort_by: 'timestamp'
})
const commentForm = ref({
  status: 'watched',
  rating: 0,
  comment: ''
})

// 评分分布数据
const ratingDistribution = ref({
  five_star_percent: 0,
  four_star_percent: 0,
  three_star_percent: 0,
  two_star_percent: 0,
  one_star_percent: 0,
  total: 0
})

const displayTitle = computed(() => {
  return movie.value?.title_cn || movie.value?.title_en || '未知电影'
})

const coverImage = computed(() => {
  if (!movie.value) return ''
  return getImageUrl(movie.value.poster_image || movie.value.banner_image)
})

// 格式化片长
const formatDuration = (minutes) => {
  if (!minutes) return ''
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return hours > 0 ? `${hours}小时${mins}分钟` : `${mins}分钟`
}

// 获取评分百分比
const getRatingPercentage = (stars) => {
  if (!movie.value?.rating) return 0

  const key = `rating_${stars}_percent`
  return movie.value.rating[key] || 0
}

// 获取评分数
const getRatingCount = (stars) => {
  return getRatingPercentage(stars)
}

// 处理星级点击
const handleStarClick = async (stars) => {
  if (!movie.value) return

  try {
    await ratingsApi.createRating({
      movie_id: movie.value.id,
      rating: stars,
      comment: ""
    })
    ElMessage.success('评分成功')
    userRating.value = stars
    isRated.value = true // 保持isRated为true，以便在界面上显示评分状态
    // 刷新评论列表，显示新的评分
    await fetchComments(movie.value.id, true)
  } catch (error) {
    ElMessage.error('评分失败')
  }
}

// 获取电影评论列表
const fetchComments = async (movieId, resetPage = false) => {
  if (resetPage) {
    commentsPagination.value.page = 1
  }
  try {
    const params = {
      page: commentsPagination.value.page,
      page_size: commentsPagination.value.page_size,
      sort_by: commentsQuery.value.sort_by,
      sort_order: 'desc'
    }
    if (commentsQuery.value.rating_filter) {
      params.rating_filter = commentsQuery.value.rating_filter
    }
    const response = await ratingsApi.getMovieRatings(movieId, params)
    if (response.data) {
      comments.value = response.data.items || []
      commentsPagination.value.total = response.data.total || 0
    }
  } catch (error) {
    console.error('Failed to fetch comments:', error)
  }
}

const handleCommentsFilterChange = async () => {
  if (!movie.value?.id) return
  await fetchComments(movie.value.id, true)
}

const handleCommentsPageChange = async () => {
  if (!movie.value?.id) return
  await fetchComments(movie.value.id)
}

// 格式化评论时间
const formatCommentTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp * 1000)
  const now = new Date()
  const diff = now - date

  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  const week = 7 * day
  const month = 30 * day
  const year = 365 * day

  if (diff < minute) {
    return '刚刚'
  } else if (diff < hour) {
    return `${Math.floor(diff / minute)}分钟前`
  } else if (diff < day) {
    return `${Math.floor(diff / hour)}小时前`
  } else if (diff < week) {
    return `${Math.floor(diff / day)}天前`
  } else if (diff < month) {
    return `${Math.floor(diff / week)}周前`
  } else if (diff < year) {
    return `${Math.floor(diff / month)}个月前`
  } else {
    return `${Math.floor(diff / year)}年前`
  }
}

// 重置评论表单
const resetCommentForm = () => {
  commentForm.value = {
    status: 'watched',
    rating: 0,
    comment: ''
  }
}

// 提交评论
const handleSubmitComment = async () => {
  if (!movie.value) return
  if (commentForm.value.rating === 0) {
    ElMessage.warning('请先评分')
    return
  }

  submittingComment.value = true
  try {
    await ratingsApi.createRating({
      movie_id: movie.value.id,
      rating: commentForm.value.rating,
      comment: commentForm.value.comment
    })
    ElMessage.success('评论成功')
    showCommentDialog.value = false

    // 更新用户状态
    if (commentForm.value.status === 'watched') {
      isWatched.value = true
    } else {
      isCollected.value = true
    }
    userRating.value = commentForm.value.rating
    isRated.value = true

    // 刷新评论列表
    await fetchComments(movie.value.id, true)
  } catch (error) {
    ElMessage.error('评论失败')
    console.error('Failed to submit comment:', error)
  } finally {
    submittingComment.value = false
  }
}

// 点赞评论
const handleLikeComment = async (commentId) => {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再使用该功能')
    return
  }

  try {
    const result = await userStore.toggleCommentLike(commentId)

    // 更新评论列表中的点赞数和状态
    const comment = comments.value.find(c => c.id === commentId)
    if (comment) {
      comment.like_count = result.like_count
      comment.liked = result.liked
    }

    ElMessage.success(result.liked ? '点赞成功' : '取消点赞')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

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
    await userStore.trackBehavior(movieId, 'browse')
    await fetchUserRating(movieId)
    await fetchInteractionStatus(movieId)
  }

  // Fetch rating distribution
  await fetchRatingDistribution(movieId)

  // Fetch comments
  await fetchComments(movieId)
})

const fetchInteractionStatus = async (movieId) => {
  try {
    const response = await behaviorApi.getStatus(movieId)
    if (response.data) {
      isCollected.value = response.data.is_collected
      isWatched.value = response.data.is_watched
      isFavorited.value = response.data.is_favorited
    }
  } catch (error) {
    console.error('Failed to fetch interaction status:', error)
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

const fetchRatingDistribution = async (movieId) => {
  try {
    const response = await ratingsApi.getRatingDistribution(movieId)
    if (response.data) {
      ratingDistribution.value = response.data
    }
  } catch (error) {
    console.error('Failed to fetch rating distribution:', error)
  }
}

const handleCollect = async () => {
  if (!movie.value) return

  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再使用该功能')
    return
  }

  if (isCollected.value) {
    await userStore.cancelBehavior(movie.value.id, 'collect')
    ElMessage.info('已取消想看')
    isCollected.value = false
    return
  }

  await userStore.trackBehavior(movie.value.id, 'collect')
  ElMessage.success('已添加到想看')
  isCollected.value = true
}

const handleWatch = async () => {
  if (!movie.value) return

  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再使用该功能')
    return
  }

  if (isWatched.value) {
    await userStore.cancelBehavior(movie.value.id, 'watch')
    ElMessage.info('已取消标记看过')
    isWatched.value = false
    return
  }

  await userStore.trackBehavior(movie.value.id, 'watch')
  ElMessage.success('已标记为看过')
  isWatched.value = true
}

const handleFavorite = async () => {
  if (!movie.value) return

  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再使用该功能')
    return
  }

  if (isFavorited.value) {
    await userStore.cancelBehavior(movie.value.id, 'favorite')
    ElMessage.info('已取消收藏')
    isFavorited.value = false
    return
  }

  await userStore.trackBehavior(movie.value.id, 'favorite')
  ElMessage.success('已添加到收藏')
  isFavorited.value = true
}

// 平台类型到Element Plus按钮类型的映射
const platformTypes = {
  tencent: '',    // 腾讯视频 - 默认色
  iqiyi: '',   // 爱奇艺
  mangotv: '', // 芒果TV
  youku: ''    // 优酷视频
}

// 平台名称映射
const platformNames = {
  tencent: '腾讯视频',
  iqiyi: '爱奇艺',
  mangotv: '芒果TV',
  youku: '优酷视频'
}

// 平台图标路径映射
const platformIcons = {
  tencent: new URL('@/assets/icons/tenxun.svg', import.meta.url).href,
  iqiyi: new URL('@/assets/icons/aiqiyi.svg', import.meta.url).href,
  mangotv: new URL('@/assets/icons/mangguo.svg', import.meta.url).href,
  youku: new URL('@/assets/icons/youku.svg', import.meta.url).href
}

// 获取平台按钮类型
const getPlatformType = (platform) => {
  return platformTypes[platform] || 'default'
}

// 获取平台显示名称
const getPlatformName = (platform) => {
  return platformNames[platform] || platform
}

// 获取平台图标路径
const getPlatformIcon = (platform) => {
  return platformIcons[platform] || ''
}

// 打开视频链接
const openVideoLink = (url) => {
  if (url) {
    window.open(url, '_blank')
  }
}

</script>

<style scoped>
.movie-detail-view {
  min-height: calc(100vh - 80px);
  padding: var(--space-2xl) var(--space-xl);
  background: var(--cinema-black);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

/* ==================== 标题区域 ==================== */
.movie-title-section {
  margin-bottom: var(--space-xl);
  text-align: left;
}

.movie-title {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 700;
  margin: 0;
  color: var(--text-gold);
  text-shadow: 0 2px 10px rgba(212, 175, 55, 0.2);
  display: flex;
  align-items: baseline;
  justify-content: flex-start;
  gap: var(--space-sm);
  flex-wrap: wrap;
}

.movie-year {
  font-size: var(--text-2xl);
  color: var(--text-secondary);
  font-weight: 400;
}

/* ==================== 主布局 ==================== */
.movie-main-layout {
  display: flex;
  gap: var(--space-2xl);
  margin-bottom: var(--space-2xl);
  align-items: start;
}

/* 左侧：海报和详细信息在同一框 */
.poster-info-card {
  flex: 1;
  background: var(--cinema-gray);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  border: 1px solid var(--gold-dark);
  display: flex;
  gap: var(--space-2xl);
}

/* 海报区域 */
.poster-section {
  flex-shrink: 0;
}

.movie-cover {
  width: 320px;
  aspect-ratio: 2/3;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--cinema-charcoal);
  box-shadow: var(--shadow-card);
  transition: transform var(--transition-base);
}

.movie-cover:hover {
  transform: scale(1.02);
}

.movie-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-cover {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--cinema-silver) 0%, var(--cinema-charcoal) 100%);
  color: var(--gold-muted);
}

/* 详细信息区域 */
.info-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.info-item {
  display: flex;
  padding: var(--space-sm) 0;
  border-bottom: 1px solid rgba(212, 175, 55, 0.1);
}

.info-item:last-child {
  border-bottom: none;
}

.info-label {
  width: 120px;
  flex-shrink: 0;
  color: var(--text-muted);
  font-weight: 500;
}

.info-value {
  flex: 1;
  color: var(--text-primary);
  line-height: 1.6;
}

.tags-value {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-xs);
}

.category-tag-inline {
  margin: 0;
}

/* 右栏：评分 */
.rating-column {
  width: 320px;
  flex-shrink: 0;
  background: var(--cinema-gray);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  border: 1px solid var(--gold-dark);
}

.rating-section {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.rating-header {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-gold);
  margin-bottom: var(--space-md);
}

.rating-score {
  margin-bottom: var(--space-sm);
}

.score-value {
  font-size: 48px;
  font-weight: 700;
  color: var(--gold-primary);
}

.rating-stars {
  display: flex;
  gap: 4px;
  margin-bottom: var(--space-lg);
  font-size: 24px;
  color: var(--gold-primary);
}

/* 评分分布 */
.rating-distribution {
  width: 100%;
  margin: var(--space-lg) 0;
}

.distribution-row {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-bottom: var(--space-xs);
}

.star-label {
  width: 40px;
  font-size: var(--text-sm);
  color: var(--text-secondary);
  flex-shrink: 0;
}

.bar-container {
  flex: 1;
  height: 20px;
  background: var(--cinema-charcoal);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--gold-dark), var(--gold-primary));
  transition: width var(--transition-slow);
}

.star-count {
  width: 45px;
  text-align: right;
  font-size: var(--text-sm);
  color: var(--text-muted);
  flex-shrink: 0;
}

.rating-count {
  font-size: var(--text-sm);
  color: var(--text-muted);
  text-align: center;
}

/* ==================== 按钮区域 ==================== */
.action-buttons {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
  margin-bottom: var(--space-2xl);
  padding: var(--space-lg);
  background: var(--cinema-gray);
  border-radius: var(--radius-lg);
  border: 1px solid var(--gold-dark);
  flex-wrap: wrap; /* 允许元素换行 */
}

.video-links {
  display: flex;
  gap: var(--space-md);
  margin-left: auto;
  flex-wrap: wrap;
}

.video-link-btn {
  font-size: var(--text-sm);
  padding: var(--space-sm) var(--space-lg);
  display: flex;
  align-items: center;
  gap: var(--space-xs);
}

.platform-icon {
  display: flex;
  align-items: center;
}

.platform-svg-icon {
  width: 20px;
  height: 20px;
  object-fit: contain;
}

.no-video-link {
  color: var(--text-muted);
  font-size: var(--text-sm);
  margin-left: auto;
}

.my-rating-inline {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-left: auto;
  /* 添加响应式样式 */
  width: 100%;
  justify-content: center;
  margin-top: var(--space-md);
}

/* 响应式处理 */
@media (max-width: 768px) {
  .video-links {
    margin-left: 0;
    width: 100%;
    justify-content: center;
  }

  .video-link-btn {
    flex: 1;
    min-width: 100px;
  }
}

.action-btn {
  padding: var(--space-md) var(--space-2xl) !important;
  font-weight: 600 !important;
  border-radius: var(--radius-lg) !important;
}

.my-rating-inline {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-left: auto;
}

.rating-label {
  color: var(--text-secondary);
  font-size: var(--text-base);
}

.rating-stars-inline {
  display: flex;
  gap: 4px;
  font-size: 28px;
  cursor: pointer;
}

.star-inline {
  color: var(--gold-muted);
  transition: color var(--transition-base);
}

.star-inline.active {
  color: var(--gold-primary);
}

.star-inline:hover {
  color: var(--gold-primary);
}

.rating-value {
  color: var(--gold-primary);
  font-weight: 600;
  font-size: var(--text-lg);
}

/* ==================== 区块卡片 ==================== */
.section-card {
  background: var(--cinema-gray);
  border-radius: var(--radius-lg);
  padding: var(--space-2xl);
  margin-bottom: var(--space-2xl);
  border: 1px solid var(--gold-dark);
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-gold);
  margin: 0 0 var(--space-lg) 0;
  padding-bottom: var(--space-md);
  border-bottom: 2px solid var(--gold-dark);
}

/* 评论区 */
.comments-section {
  margin-bottom: var(--space-2xl);
}

.comments-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-md);
  margin-bottom: var(--space-lg);
}

.comments-toolbar .section-title {
  margin-bottom: 0;
  border-bottom: none;
  padding-bottom: 0;
}

.comments-filters {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.comments-filters :deep(.el-select) {
  width: 140px;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.comment-item {
  background: var(--cinema-charcoal);
  padding: var(--space-lg);
  border-radius: var(--radius-lg);
  border: 1px solid rgba(212, 175, 55, 0.1);
  transition: border-color var(--transition-base);
}

.comment-item:hover {
  border-color: var(--gold-dark);
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--space-md);
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.username {
  font-weight: 600;
  color: var(--text-primary);
}

.comment-time {
  font-size: var(--text-sm);
  color: var(--text-muted);
}

.comment-tags {
  display: flex;
  gap: var(--space-xs);
}

.comment-content {
  margin-bottom: var(--space-md);
}

.comment-content .rating-stars {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: var(--space-sm);
  font-size: var(--text-lg);
  color: var(--gold-primary);
}

.comment-content .rating-score {
  margin-left: var(--space-sm);
  font-size: var(--text-base);
  color: var(--gold-primary);
  font-weight: 600;
}

.comment-text {
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

.comment-footer {
  display: flex;
  justify-content: flex-end;
}

.no-comments {
  text-align: center;
  padding: var(--space-2xl) 0;
}

.comments-pagination {
  display: flex;
  justify-content: center;
  margin-top: var(--space-xl);
}

/* 评论弹窗 */
.rating-stars-input {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 24px;
  color: var(--gold-primary);
  cursor: pointer;
}

.rating-stars-input .star-input {
  transition: color var(--transition-base);
}

.rating-stars-input .star-input:hover {
  color: var(--gold-primary);
}

.rating-stars-input .star-input.active {
  color: var(--gold-primary);
}

.rating-value-input {
  margin-left: var(--space-sm);
  font-size: var(--text-base);
  color: var(--gold-primary);
  font-weight: 600;
}

/* 剧情简介 */
.synopsis-text {
  color: var(--text-secondary);
  line-height: 2;
  font-size: var(--text-base);
  margin: 0;
  white-space: pre-wrap;
}

/* ==================== 分割线 ==================== */
:deep(.el-divider) {
  border-color: var(--cinema-silver);
  margin: var(--space-xl) 0;
}

/* ==================== 响应式 ==================== */
@media (max-width: 1200px) {
  .poster-info-card {
    flex-direction: column;
  }

  .poster-section {
    display: flex;
    justify-content: center;
  }

  .movie-cover {
    width: 280px;
  }

  .info-label {
    width: 100px;
  }
}

@media (max-width: 992px) {
  .movie-main-layout {
    flex-direction: column;
  }

  .rating-column {
    width: 100%;
  }

  .movie-cover {
    width: 240px;
  }

  .action-buttons {
    flex-wrap: wrap;
  }

  .my-rating-inline {
    margin-left: 0;
    width: 100%;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .movie-detail-view {
    padding: var(--space-lg) var(--space-md);
  }

  .movie-title {
    font-size: var(--text-2xl);
    flex-direction: column;
    gap: var(--space-xs);
  }

  .movie-year {
    font-size: var(--text-lg);
  }

  .poster-info-card {
    padding: var(--space-lg);
    gap: var(--space-lg);
  }

  .movie-cover {
    width: 200px;
  }

  .comments-toolbar {
    flex-direction: column;
    align-items: flex-start;
  }

  .comments-filters {
    width: 100%;
    flex-wrap: wrap;
  }

  .comments-filters :deep(.el-select) {
    width: calc(50% - 4px);
    min-width: 140px;
  }

  .info-label {
    width: 80px;
    font-size: var(--text-sm);
  }

  .info-value {
    font-size: var(--text-sm);
  }

  .section-card {
    padding: var(--space-lg);
  }

  .section-title {
    font-size: var(--text-xl);
  }

  .action-buttons {
    flex-direction: column;
    align-items: stretch;
  }

  .action-btn {
    width: 100%;
  }

  .video-links {
    margin-left: 0;
    width: 100%;
    flex-wrap: wrap;
  }

  .video-link-btn {
    flex: 1;
    min-width: 100px;
  }

  .my-rating-inline {
    justify-content: flex-start;
  }
}
</style>
