<template>
  <div class="recommendations-view">
    <!-- Cinematic Background Layers -->
    <div class="cinematic-bg">
      <div class="gradient-mesh"></div>
      <div class="film-grain"></div>
      <div class="vignette"></div>
    </div>

    <div class="container">
      <!-- Hero Section -->
      <header class="hero-section">
        <div class="hero-decoration-top"></div>
        <div class="hero-content">
          <div class="hero-badge">
            <el-icon class="badge-icon"><Star /></el-icon>
            <span>专属推荐</span>
          </div>

          <h1 class="hero-title">
            <span class="title-line">为您</span>
            <span class="title-line title-accent">推荐</span>
          </h1>

          <p class="hero-subtitle">
            基于您的观影偏好精心挑选
          </p>

          <!-- Cache Status Cards -->
          <div v-if="cacheStatus" class="status-cards">
            <div class="status-card">
              <div class="card-icon">
                <el-icon><Clock /></el-icon>
              </div>
              <div class="card-content">
                <span class="card-label">更新时间</span>
                <span class="card-value">{{ cacheStatus.latest_date }}</span>
              </div>
            </div>

            <div class="status-card card-gold">
              <div class="card-icon">
                <el-icon><Operation /></el-icon>
              </div>
              <div class="card-content">
                <span class="card-label">AI 模型</span>
                <span class="card-value">{{ cacheStatus.model_version }}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="hero-actions">
          <button
            class="refresh-btn"
            @click="refreshRecommendations"
            :disabled="userStore.loading"
          >
            <span class="btn-content">
              <el-icon class="btn-icon" :class="{ rotating: userStore.loading }">
                <Refresh />
              </el-icon>
              <span class="btn-text">{{ userStore.loading ? '刷新中...' : '刷新推荐' }}</span>
            </span>
            <span class="btn-shine"></span>
          </button>
        </div>

        <div class="hero-decoration-bottom"></div>
      </header>

      <!-- Content Section -->
      <main class="content-section">
        <transition name="curtain" mode="out-in">
          <div v-if="userStore.recommendations.length > 0" key="content" class="recommendations-grid">
            <div class="grid-header">
              <div class="grid-title-line"></div>
              <h2 class="grid-title">
                {{ userStore.recommendations.length }} 部精选电影
              </h2>
              <div class="grid-title-line"></div>
            </div>

            <MovieGrid
              :movies="formattedRecommendations"
              :loading="userStore.loading"
            />
          </div>

          <div v-else key="empty" class="empty-state">
            <div class="empty-illustration">
              <div class="empty-film-strip">
                <div class="film-frame"></div>
                <div class="film-frame"></div>
                <div class="film-frame"></div>
                <div class="film-frame"></div>
              </div>
              <el-icon class="empty-icon"><VideoCamera /></el-icon>
            </div>

            <h3 class="empty-title">暂无推荐</h3>
            <p class="empty-description">
              多浏览和评分电影，让AI更懂您的品味
            </p>

            <button class="explore-btn" @click="router.push('/movies')">
              <span>去浏览电影</span>
              <el-icon><ArrowRight /></el-icon>
            </button>
          </div>
        </transition>
      </main>
    </div>
  </div>
</template>

<script setup>
import { onMounted, computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Refresh, Clock, Operation, Star, VideoCamera, ArrowRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/user'
import { recommendationsApi } from '../api/recommendations'
import MovieGrid from '../components/MovieGrid.vue'

const router = useRouter()
const userStore = useUserStore()
const cacheStatus = ref(null)

// 格式化推荐数据以适配 MovieGrid 组件
const formattedRecommendations = computed(() => {
  return userStore.recommendations.map((item) => ({
    id: item.movie_id || item.id,
    title_cn: item.title_cn,
    title_en: item.title_en,
    poster_image: item.poster_image || item.cover_image,
    banner_image: item.banner_image,
    rating: item.rating || { average_rating: item.avg_rating }
  }))
})

onMounted(async () => {
  if (userStore.recommendations.length === 0) {
    await userStore.fetchRecommendations()
  }
  await fetchCacheStatus()
})

const refreshRecommendations = async () => {
  await userStore.fetchRecommendations()
  await fetchCacheStatus()
  ElMessage.success('推荐列表已更新')
}

const fetchCacheStatus = async () => {
  try {
    const response = await recommendationsApi.getCacheStatus()
    if (response.data.cache_info && response.data.cache_info.length > 0) {
      cacheStatus.value = response.data.cache_info[0]
    }
  } catch (error) {
    console.warn('无法获取缓存状态:', error)
  }
}
</script>

<style scoped>
/* ==================== Base Layout ==================== */
.recommendations-view {
  min-height: calc(100vh - 80px);
  position: relative;
  overflow: hidden;
  padding-top: 80px; /* 为导航栏留出空间 */
}

/* ==================== Cinematic Background ==================== */
.cinematic-bg {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
}

.gradient-mesh {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse at 20% 20%, rgba(212, 175, 55, 0.12) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 30%, rgba(92, 74, 26, 0.08) 0%, transparent 40%),
    radial-gradient(ellipse at 40% 80%, rgba(138, 115, 37, 0.06) 0%, transparent 45%),
    radial-gradient(ellipse at 70% 70%, rgba(212, 175, 55, 0.1) 0%, transparent 50%);
  animation: mesh-drift 20s ease-in-out infinite;
}

@keyframes mesh-drift {
  0%, 100% {
    opacity: 0.6;
    transform: scale(1) translate(0, 0);
  }
  50% {
    opacity: 1;
    transform: scale(1.1) translate(-20px, -10px);
  }
}

.film-grain {
  position: absolute;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E");
  opacity: 0.5;
  pointer-events: none;
}

.vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at center, transparent 0%, rgba(10, 10, 10, 0.4) 100%);
}

/* ==================== Container ==================== */
.container {
  position: relative;
  z-index: 1;
  max-width: 1400px;
  margin: 0 auto;
  padding: var(--space-3xl) var(--space-2xl);
}

/* ==================== Hero Section ==================== */
.hero-section {
  position: relative;
  margin-bottom: var(--space-4xl);
  padding-bottom: var(--space-lg);
  animation: hero-reveal 1s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes hero-reveal {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero-decoration-top,
.hero-decoration-bottom {
  position: absolute;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg,
    transparent 0%,
    var(--gold-primary) 20%,
    var(--gold-primary) 80%,
    transparent 100%);
}

.hero-decoration-top {
  top: 0;
}

.hero-decoration-bottom {
  bottom: 0;
}

.hero-content {
  padding: var(--space-3xl) 0;
  text-align: center;
}

/* Badge */
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-sm) var(--space-lg);
  background: rgba(212, 175, 55, 0.1);
  border: 1px solid var(--gold-primary);
  border-radius: var(--radius-2xl);
  color: var(--gold-primary);
  font-size: var(--text-sm);
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-bottom: var(--space-lg);
  animation: badge-glow 3s ease-in-out infinite;
}

@keyframes badge-glow {
  0%, 100% {
    box-shadow: 0 0 20px rgba(212, 175, 55, 0.2);
  }
  50% {
    box-shadow: 0 0 30px rgba(212, 175, 55, 0.4);
  }
}

.badge-icon {
  font-size: 18px;
}

/* Title */
.hero-title {
  font-family: var(--font-display);
  font-size: clamp(var(--text-5xl), 8vw, var(--text-6xl));
  font-weight: 700;
  line-height: 1.1;
  margin: 0 0 var(--space-lg) 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-xs);
}

.title-line {
  display: block;
  color: var(--text-primary);
  transition: all var(--transition-slow);
}

.title-accent {
  background: var(--gradient-gold);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  position: relative;
}

.title-accent::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 3px;
  background: var(--gradient-gold);
  border-radius: var(--radius-full);
  box-shadow: var(--glow-gold);
}

/* Subtitle */
.hero-subtitle {
  font-family: var(--font-body);
  font-size: var(--text-xl);
  color: var(--text-secondary);
  margin: 0 0 var(--space-2xl) 0;
  letter-spacing: 0.05em;
}

/* Status Cards */
.status-cards {
  display: flex;
  justify-content: center;
  gap: var(--space-lg);
  flex-wrap: wrap;
}

.status-card {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  padding: var(--space-md) var(--space-lg);
  background: rgba(31, 31, 31, 0.6);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
  animation: card-fade-in 0.6s ease-out backwards;
}

.status-card:nth-child(1) {
  animation-delay: 0.2s;
}

.status-card:nth-child(2) {
  animation-delay: 0.4s;
}

@keyframes card-fade-in {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.status-card:hover {
  border-color: var(--gold-muted);
  transform: translateY(-4px);
  box-shadow: var(--shadow-card-hover);
}

.status-card.card-gold {
  border-color: var(--gold-dark);
  background: rgba(92, 74, 26, 0.15);
}

.card-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  background: var(--cinema-charcoal);
  color: var(--text-secondary);
  font-size: 20px;
  transition: all var(--transition-base);
}

.status-card.card-gold .card-icon {
  background: var(--gold-primary);
  color: var(--cinema-black);
}

.card-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
  text-align: left;
}

.card-label {
  font-size: var(--text-xs);
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.card-value {
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
}

/* ==================== Hero Actions ==================== */
.hero-actions {
  display: flex;
  justify-content: center;
  margin-top: var(--space-md);
}

.refresh-btn {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-md) var(--space-3xl);
  background: var(--gradient-gold);
  border: none;
  border-radius: var(--radius-xl);
  color: var(--cinema-black);
  font-family: var(--font-body);
  font-size: var(--text-lg);
  font-weight: 600;
  letter-spacing: 0.02em;
  cursor: pointer;
  overflow: hidden;
  transition: all var(--transition-base);
  box-shadow: var(--shadow-glow);
}

.refresh-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-glow-strong), var(--glow-gold-strong);
}

.refresh-btn:active:not(:disabled) {
  transform: translateY(0);
}

.refresh-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-content {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  position: relative;
  z-index: 1;
}

.btn-icon {
  font-size: 20px;
  transition: transform var(--transition-base);
}

.btn-icon.rotating {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.btn-text {
  font-weight: 700;
}

.btn-shine {
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent);
  transition: left 0.6s;
}

.refresh-btn:hover .btn-shine {
  left: 100%;
}

/* ==================== Content Section ==================== */
.content-section {
  position: relative;
  margin-top: var(--space-3xl);
}

.recommendations-grid {
  animation: content-fade-in 0.8s ease-out 0.3s backwards;
}

@keyframes content-fade-in {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.grid-header {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
  margin-bottom: var(--space-2xl);
}

.grid-title-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg,
    transparent 0%,
    var(--gold-primary) 50%,
    transparent 100%);
}

.grid-title {
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text-gold);
  margin: 0;
  white-space: nowrap;
  letter-spacing: 0.05em;
}

/* ==================== Empty State ==================== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-4xl) var(--space-2xl);
  text-align: center;
  animation: empty-reveal 0.8s ease-out;
}

@keyframes empty-reveal {
  from {
    opacity: 0;
    transform: scale(0.95);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.empty-illustration {
  position: relative;
  margin-bottom: var(--space-2xl);
}

.empty-film-strip {
  display: flex;
  gap: var(--space-sm);
  margin-bottom: var(--space-lg);
}

.film-frame {
  width: 40px;
  height: 56px;
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-sm);
  animation: frame-dance 2s ease-in-out infinite;
}

.film-frame:nth-child(1) { animation-delay: 0s; }
.film-frame:nth-child(2) { animation-delay: 0.2s; }
.film-frame:nth-child(3) { animation-delay: 0.4s; }
.film-frame:nth-child(4) { animation-delay: 0.6s; }

@keyframes frame-dance {
  0%, 100% {
    transform: translateY(0);
    border-color: var(--cinema-silver);
  }
  50% {
    transform: translateY(-8px);
    border-color: var(--gold-muted);
  }
}

.empty-icon {
  font-size: 64px;
  color: var(--gold-muted);
  display: block;
  margin: 0 auto;
  animation: icon-pulse 3s ease-in-out infinite;
}

@keyframes icon-pulse {
  0%, 100% {
    opacity: 0.5;
    transform: scale(1);
  }
  50% {
    opacity: 1;
    transform: scale(1.05);
  }
}

.empty-title {
  font-family: var(--font-display);
  font-size: var(--text-3xl);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-md) 0;
}

.empty-description {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin: 0 0 var(--space-2xl) 0;
  max-width: 400px;
}

.explore-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-md) var(--space-xl);
  background: transparent;
  border: 2px solid var(--gold-primary);
  border-radius: var(--radius-lg);
  color: var(--gold-primary);
  font-family: var(--font-body);
  font-size: var(--text-base);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-base);
}

.explore-btn:hover {
  background: var(--gold-primary);
  color: var(--cinema-black);
  box-shadow: var(--glow-gold);
  transform: translateX(4px);
}

.explore-btn .el-icon {
  font-size: 18px;
  transition: transform var(--transition-base);
}

.explore-btn:hover .el-icon {
  transform: translateX(4px);
}

/* ==================== Curtain Transition ==================== */
.curtain-enter-active,
.curtain-leave-active {
  transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.curtain-enter-from {
  opacity: 0;
  transform: translateY(-20px);
}

.curtain-leave-to {
  opacity: 0;
  transform: translateY(20px);
}

/* ==================== Responsive Design ==================== */
@media (max-width: 768px) {
  .container {
    padding: var(--space-xl) var(--space-md);
  }

  .hero-content {
    padding: var(--space-xl) 0;
  }

  .hero-badge {
    font-size: var(--text-xs);
    padding: var(--space-xs) var(--space-md);
  }

  .hero-title {
    font-size: var(--text-4xl);
  }

  .hero-subtitle {
    font-size: var(--text-base);
  }

  .status-cards {
    flex-direction: column;
    align-items: stretch;
    gap: var(--space-md);
  }

  .status-card {
    justify-content: center;
  }

  .card-content {
    align-items: center;
    text-align: center;
  }

  .refresh-btn {
    padding: var(--space-sm) var(--space-xl);
    font-size: var(--text-base);
  }

  .grid-header {
    flex-direction: column;
    gap: var(--space-md);
  }

  .grid-title-line {
    width: 100%;
  }

  .empty-state {
    padding: var(--space-2xl) var(--space-md);
  }

  .empty-film-strip {
    gap: var(--space-xs);
  }

  .film-frame {
    width: 32px;
    height: 44px;
  }

  .empty-icon {
    font-size: 48px;
  }

  .empty-title {
    font-size: var(--text-2xl);
  }

  .empty-description {
    font-size: var(--text-base);
  }
}

/* ==================== MovieGrid Integration ==================== */
:deep(.movie-grid) {
  animation: grid-reveal 0.8s ease-out 0.5s backwards;
}

@keyframes grid-reveal {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

:deep(.el-col) {
  animation: movie-fade-in 0.6s ease-out backwards;
}

:deep(.el-col:nth-child(1)) { animation-delay: 0.1s; }
:deep(.el-col:nth-child(2)) { animation-delay: 0.15s; }
:deep(.el-col:nth-child(3)) { animation-delay: 0.2s; }
:deep(.el-col:nth-child(4)) { animation-delay: 0.25s; }
:deep(.el-col:nth-child(5)) { animation-delay: 0.3s; }
:deep(.el-col:nth-child(6)) { animation-delay: 0.35s; }
:deep(.el-col:nth-child(7)) { animation-delay: 0.4s; }
:deep(.el-col:nth-child(8)) { animation-delay: 0.45s; }
:deep(.el-col:nth-child(9)) { animation-delay: 0.5s; }
:deep(.el-col:nth-child(10)) { animation-delay: 0.55s; }
:deep(.el-col:nth-child(11)) { animation-delay: 0.6s; }
:deep(.el-col:nth-child(12)) { animation-delay: 0.65s; }

@keyframes movie-fade-in {
  from {
    opacity: 0;
    transform: scale(0.9) translateY(20px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}
</style>
