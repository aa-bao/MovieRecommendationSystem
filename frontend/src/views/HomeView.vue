<template>
  <div class="home-view">
    <!-- 轮播图区域 -->
    <section class="carousel-section">
      <div class="carousel-container">
        <div class="carousel-overlay"></div>
        <el-carousel
          v-if="moviesStore.hotMovies.length > 0"
          :interval="5000"
          height="650px"
          class="main-carousel"
        >
          <el-carousel-item v-for="movie in moviesStore.hotMovies.slice(0, 5)" :key="movie.id">
            <div class="carousel-item">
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
                      {{ movie.categories?.[0] || '剧情' }}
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
          <el-button type="text" @click="goToMovies" class="more-button">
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
                <span class="badge">{{ movie.episode_count || '全' }}集</span>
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

    <!-- 底部区域 -->
    <footer class="footer">
      <div class="footer-content">
        <div class="footer-section">
          <h4 class="footer-title">关于我们</h4>
          <p class="footer-text">专业的电影推荐平台</p>
        </div>
        <div class="footer-section">
          <h4 class="footer-title">联系我们</h4>
          <p class="footer-text">contact@movierecommender.com</p>
        </div>
        <div class="footer-section">
          <h4 class="footer-title">版权信息</h4>
          <p class="footer-text">© 2025 电影推荐系统</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMoviesStore } from '@/store/movies'
import { useImageUrl } from '@/composables/useImageUrl'
import { ArrowRight } from '@element-plus/icons-vue'
import { ElCarousel, ElCarouselItem } from 'element-plus'

const router = useRouter()
const moviesStore = useMoviesStore()
const { getImageUrl } = useImageUrl()

const hotMovies = ref([])

onMounted(async () => {
  await moviesStore.fetchHotMovies(14)
  hotMovies.value = moviesStore.hotMovies.slice(0, 14)
})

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
  padding: var(--space-5xl) var(--space-4xl);
  background: linear-gradient(to top, rgba(0, 0, 0, 0.95), transparent);
  z-index: 3;
}

.caption-content {
  max-width: 900px;
  margin-left: 80px;
}

.movie-info {
  color: #ffffff;
}

.movie-tag {
  display: inline-flex;
  align-items: center;
  gap: var(--space-sm);
  color: #e0e0e0;
  font-size: var(--text-2xl);
  font-weight: 700;
  margin-bottom: var(--space-lg);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.tag-line {
  width: 3px;
  height: 28px;
  background: var(--gold-muted);
  border-radius: 2px;
}

.movie-title {
  font-family: var(--font-display);
  font-size: var(--text-8xl);
  font-weight: 1000;
  margin: 0 0 var(--space-lg);
  color: #ffffff;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.9);
  line-height: 1.2;
  letter-spacing: 1px;
}

.movie-description {
  font-size: var(--text-lg);
  color: #ffffff;
  line-height: 1.6;
  max-width: 800px;
  text-shadow: 0 1px 5px rgba(0, 0, 0, 0.8);
  background: rgba(0, 0, 0, 0.3);
  border-radius: var(--radius-sm);
  text-align: left;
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
