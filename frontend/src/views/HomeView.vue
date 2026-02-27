<template>
  <div class="home-view">
    <!-- 轮播图区域 -->
    <section class="carousel-section">
      <div class="carousel-container">
        <div class="carousel-overlay"></div>
        <div v-if="loading" class="carousel-loading">
          <div class="loading-spinner"></div>
        </div>
        <el-carousel
          v-else-if="bannerMovies.length > 0"
          :interval="5000"
          height="650px"
          class="main-carousel"
        >
          <el-carousel-item v-for="movie in bannerMovies" :key="movie.id">
            <div class="carousel-item" @click="goToMovieDetail(movie.movie_id)">
              <img
                :src="getImageUrl(movie.banner_image || movie.poster_image)"
                :alt="movie.title_cn || movie.title_en"
                class="carousel-image"
              />
              <div class="carousel-caption">
                <div class="caption-content">
                  <div class="movie-info">
                    <div class="movie-tag">
                      <span class="tag-line"></span>
                      {{ getFirstGenre(movie.genres) }}
                    </div>
                    <h2 class="movie-title">{{ movie.title_cn || movie.title_en }}</h2>
                    <p class="movie-description">{{ movie.description || '精彩剧情，值得一看' }}</p>
                  </div>
                </div>
              </div>
            </div>
          </el-carousel-item>
        </el-carousel>
      </div>
    </section>



    <!-- 最新热播 -->
    <section class="hot-section">
      <div class="hot-container">
        <div class="section-header">
          <h3 class="section-title">最新热播</h3>
          <el-button link @click="goToMovies" class="more-button">
            查看全部 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
        <div class="movie-grid">
          <div
            v-for="movie in hotMovies"
            :key="movie.id"
            class="movie-item"
            @click="goToMovieDetail(movie.id)"
          >
            <div class="movie-poster-wrapper">
              <img
                :src="getImageUrl(movie.poster_image)"
                :alt="movie.title_cn"
                class="movie-poster"
              />
              <div class="poster-overlay">
                <span class="badge">{{ movie.genres?.[0] || '剧情' }}</span>
              </div>
            </div>
            <div class="movie-info">
              <h4 class="movie-title">{{ movie.title_cn }}</h4>
              <p class="movie-desc">{{ movie.description || '精彩剧情' }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

   
  </div>
</template>

<script setup>
import { ref, onMounted, onActivated } from 'vue'
import { useRouter } from 'vue-router'
import { useMoviesStore } from '@/store/movies'
import { useImageUrl } from '@/composables/useImageUrl'
import { ArrowRight } from '@element-plus/icons-vue'
import { ElCarousel, ElCarouselItem } from 'element-plus'
import api from '@/api/index'

const router = useRouter()
const moviesStore = useMoviesStore()
const { getImageUrl } = useImageUrl()

const hotMovies = ref([])
const bannerMovies = ref([])
const loading = ref(true)

const getFirstGenre = (genres) => {
  if (!genres) return '剧情'
  if (typeof genres === 'string') {
    return genres.split('/')[0]
  }
  if (Array.isArray(genres)) {
    return genres[0]
  }
  return '剧情'
}

const fetchData = async () => {
  loading.value = true
  try {
    await Promise.all([
      fetchBannerMovies(),
      fetchHotMovies()
    ])
  } catch (error) {
    console.error('加载数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
onActivated(fetchData)

const fetchBannerMovies = async () => {
  try {
    const response = await api.get('/banners/active')
    bannerMovies.value = response.data || []
  } catch (error) {
    console.error('获取轮播图失败:', error)
  }
}

const fetchHotMovies = async () => {
  await moviesStore.fetchHotMovies(14)
  hotMovies.value = moviesStore.hotMovies.slice(0, 14)
}

const goToMovieDetail = (movieId) => {
  router.push(`/movies/${movieId}`)
}

const goToMovies = () => {
  router.push('/movies')
}
</script>

<style scoped>
.home-view {
  min-height: 100vh;
  background: var(--cinema-black);
  position: relative;
}

/* ==================== 轮播图区域 ==================== */
.carousel-section {
  margin-top: 0;
  position: relative;
  height: 650px;
}

.carousel-container {
  position: relative;
  height: 100%;
  overflow: hidden;
}

.carousel-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--cinema-black);
  z-index: 1;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(212, 175, 55, 0.3);
  border-top: 4px solid #d4af37;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.carousel-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(to right, rgba(0, 0, 0, 0.8), transparent 10%, transparent 90%, rgba(0, 0, 0, 0.8));
  z-index: 2;
  pointer-events: none;
}

.carousel-item {
  position: relative;
  height: 100%;
  cursor: pointer;
}

.carousel-image {
  width: 100%;
  height: 100%;
  object-fit: fill;
  transition: transform var(--transition-slow);
}

.carousel-item:hover .carousel-image {
  transform: scale(1.02);
}

.carousel-caption {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 80px 60px;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.95) 0%, rgba(0, 0, 0, 0.7) 50%, transparent 100%);
  z-index: 3;
}

.caption-content {
  max-width: 900px;
  margin-left: 80px;
}

/* 轮播图区域的电影信息 - 标题最大 */
.carousel-caption .movie-info {
  color: #ffffff;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 类型标签 - 较小 */
.carousel-caption .movie-tag {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  color: #d4af37;
  font-size: 18px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 3px;
  margin-bottom: 0;
}

.carousel-caption .tag-line {
  width: 4px;
  height: 24px;
  background: #d4af37;
  border-radius: 2px;
}

/* 电影标题 - 最大 */
.carousel-caption .movie-title {
  font-family: var(--font-display);
  font-size: 50px !important;
  font-weight: 800;
  margin: 0;
  color: #ffffff;
  text-shadow: 0 4px 30px rgba(0, 0, 0, 0.9);
  line-height: 1.1;
  letter-spacing: 2px;
  max-width: 800px;
}

/* 电影描述 - 中等 */
.carousel-caption .movie-description {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.6;
  max-width: 600px;
  margin-top: 8px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.8);
}
/* ==================== 搜索栏 ==================== */
.search-section {
  position: relative;
  padding: var(--space-4xl) var(--space-2xl);
  background: linear-gradient(to bottom, rgba(0, 0, 0, 0.95), #0a0a0a);
}

.search-container {
  max-width: 1600px;
  margin: 0 auto;
  display: flex;
  justify-content: center;
}

.search-input {
  width: 100%;
  max-width: 1000px;
  border-radius: var(--radius-xl);
}

:deep(.el-input__wrapper) {
  background: #1a1a1a !important;
  border: 1px solid #333 !important;
  border-radius: var(--radius-xl) !important;
  padding: 0 var(--space-lg) !important;
  height: 60px !important;
}

:deep(.el-input__inner) {
  font-size: var(--text-lg) !important;
  line-height: 60px !important;
  color: #fff !important;
}

.search-icon {
  color: #a0a0a0;
  transition: all var(--transition-base);
  font-size: var(--text-lg);
}

.search-input:focus-within .search-icon {
  color: #d4af37;
  transform: scale(1.1);
}

.search-button {
  background: linear-gradient(135deg, #d4af37 0%, #f7ef8a 100%) !important;
  border: none !important;
  color: #0a0a0a !important;
  font-weight: 600 !important;
  border-radius: 0 var(--radius-xl) var(--radius-xl) 0 !important;
  padding: 0 var(--space-2xl);
  height: 60px;
  font-size: var(--text-base);
  transition: all var(--transition-smooth);
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
}

.search-button:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.4) !important;
}

/* ==================== 最新热播 ==================== */
.hot-section {
  padding: var(--space-4xl) var(--space-2xl);
  background: #0a0a0a;
  border-top: 1px solid #2a2a2a;
}

.hot-container {
  max-width: 1600px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-2xl);
}

.more-button {
  color: #a0a0a0;
  font-size: var(--text-sm);
  transition: all var(--transition-base);
}

.more-button:hover {
  color: #d4af37;
  transform: translateX(4px);
}

.movie-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: var(--space-lg);
}

.movie-item {
  cursor: pointer;
  transition: all var(--transition-smooth);
}

.movie-item:hover {
  transform: translateY(-5px);
}

.movie-poster-wrapper {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-md);
  margin-bottom: var(--space-md);
  border: 1px solid #2a2a2a;
}

.movie-poster {
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  transition: transform var(--transition-smooth);
}

.movie-item:hover .movie-poster {
  transform: scale(1.1);
}

.poster-overlay {
  position: absolute;
  top: var(--space-xs);
  right: var(--space-xs);
}

.badge {
  display: inline-block;
  padding: var(--space-xs) var(--space-sm);
  background: rgba(212, 175, 55, 0.9);
  color: #0a0a0a;
  font-size: var(--text-xs);
  font-weight: 600;
  border-radius: var(--radius-sm);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.5);
}

.movie-info {
  padding: 0 var(--space-xs);
}

.movie-title {
  font-family: var(--font-display);
  font-size: var(--text-base);
  font-weight: 600;
  color: #d4af37;
  margin: 0 0 var(--space-xs);
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.movie-desc {
  font-size: var(--text-xs);
  color: #a0a0a0;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
}

/* ==================== 底部区域 ==================== */
.footer {
  padding: var(--space-4xl) var(--space-2xl);
  background: #050505;
  border-top: 1px solid #2a2a2a;
  margin-top: var(--space-4xl);
}

.footer-content {
  max-width: 1600px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--space-3xl);
}

.footer-section {
  text-align: center;
}

.footer-title {
  font-family: var(--font-display);
  font-size: var(--text-lg);
  font-weight: 600;
  color: #d4af37;
  margin-bottom: var(--space-md);
}

.footer-text {
  font-size: var(--text-sm);
  color: #a0a0a0;
  line-height: 1.6;
}

/* ==================== 响应式 ==================== */
@media (max-width: 1200px) {
  .nav-content {
    padding: 0 var(--space-xl);
  }

  .movie-grid {
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  }
}

@media (max-width: 768px) {
  .nav-content {
    padding: 0 var(--space-lg);
    height: 50px;
  }

  .site-logo {
    font-size: var(--text-lg);
  }

  .nav-menu {
    display: none;
  }

  .download-button {
    padding: var(--space-xs) var(--space-md);
    font-size: var(--text-xs);
  }

  .carousel-section {
    height: 400px;
  }

  .carousel-caption {
    padding: var(--space-2xl) var(--space-lg);
  }

  .movie-title {
    font-size: var(--text-xl);
  }

  .movie-description {
    font-size: var(--text-sm);
  }

  .movie-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  }

  .category-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 480px) {
  .nav-content {
    padding: 0 var(--space-md);
  }

  .site-logo {
    font-size: var(--text-base);
  }

  .carousel-section {
    height: 300px;
  }

  .carousel-caption {
    padding: var(--space-xl) var(--space-md);
  }

  .movie-title {
    font-size: var(--text-lg);
  }

  .movie-description {
    font-size: var(--text-xs);
  }

  .category-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .movie-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-lg);
  }
}
</style>
