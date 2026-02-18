<template>
  <div class="movie-carousel">
    <h2 class="section-title">{{ title }}</h2>
    <el-carousel
      :interval="interval"
      arrow="hover"
      height="500px"
      v-if="movies.length > 0"
    >
      <el-carousel-item v-for="movie in movies" :key="movie.id">
        <div class="carousel-item-content" @click="handleClick(movie)">
          <div class="image-container">
            <img
              v-if="movie.banner_image || movie.poster_image"
              :src="getImageUrl(movie.banner_image || movie.poster_image)"
              :alt="movie.title_cn || movie.title_en"
            />
          </div>
          <div class="carousel-info">
            <h3>{{ displayTitle(movie) }}</h3>
            <p v-if="movie.description" class="description">{{ movie.description }}</p>
            <div class="rating" v-if="movie.rating && movie.rating.average_rating > 0">
              <el-icon><Star /></el-icon>
              {{ movie.rating.average_rating.toFixed(2) }}
            </div>
          </div>
        </div>
      </el-carousel-item>
    </el-carousel>

    <el-empty v-else description="暂无推荐电影" />
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { Star } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { useImageUrl } from '@/composables/useImageUrl'

const props = defineProps({
  movies: {
    type: Array,
    required: true
  },
  title: {
    type: String,
    default: '热门推荐'
  },
  interval: {
    type: Number,
    default: 5000
  }
})

// Use props to avoid unused variable warning
console.log('Carousel movies:', props.movies.length)

const router = useRouter()
const userStore = useUserStore()
const { getImageUrl } = useImageUrl()

const displayTitle = (movie) => {
  return movie.title_cn || movie.title_en || '未知电影'
}

const handleClick = (movie) => {
  userStore.trackBehavior(movie.id, 'click')
  router.push(`/movies/${movie.id}`)
}
</script>

<style scoped>
.movie-carousel {
  margin-bottom: var(--space-2xl);
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 600;
  margin-bottom: var(--space-lg);
  color: var(--text-primary);
  position: relative;
  padding-left: var(--space-md);
}

.section-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 100%;
  background: var(--gradient-gold);
  border-radius: var(--radius-sm);
}

/* ==================== 轮播容器 ==================== */
:deep(.el-carousel__container) {
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

:deep(.el-carousel__arrow) {
  background: rgba(10, 10, 10, 0.8) !important;
  border: 1px solid var(--gold-primary);
  color: var(--gold-primary) !important;
  width: 48px;
  height: 48px;
  transition: all var(--transition-base);
}

:deep(.el-carousel__arrow:hover) {
  background: var(--gold-primary) !important;
  color: var(--cinema-black) !important;
  box-shadow: var(--glow-gold);
}

:deep(.el-carousel__indicators) {
  bottom: var(--space-lg);
}

:deep(.el-carousel__indicator button) {
  background: var(--cinema-silver);
  opacity: 0.5;
  transition: all var(--transition-base);
}

:deep(.el-carousel__indicator.is-active button) {
  background: var(--gold-primary);
  opacity: 1;
  box-shadow: var(--glow-gold);
}

/* ==================== 轮播项内容 ==================== */
.carousel-item-content {
  position: relative;
  width: 100%;
  height: 100%;
  cursor: pointer;
  overflow: hidden;
}

/* 固定宽高比容器 (21:9 电影宽银幕比例) */
.image-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: var(--cinema-dark);
  aspect-ratio: 21 / 9;
}

.image-container img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  transition: transform var(--transition-slow);
}

.carousel-item-content:hover .image-container img {
  transform: scale(1.05);
}

.carousel-info {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(10, 10, 10, 0.95), rgba(10, 10, 10, 0.7), transparent);
  padding: var(--space-3xl) var(--space-xl) var(--space-xl);
  color: var(--text-primary);
  z-index: 10;
}

.carousel-info h3 {
  font-family: var(--font-display);
  font-size: var(--text-3xl);
  margin: 0 0 var(--space-sm) 0;
  color: var(--text-gold);
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.8);
}

.description {
  font-size: var(--text-sm);
  opacity: 0.9;
  margin: 0 0 var(--space-md) 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  color: var(--text-secondary);
  line-height: 1.6;
}

.rating {
  display: inline-flex;
  align-items: center;
  gap: var(--space-xs);
  color: var(--gold-primary);
  font-weight: 700;
  font-size: var(--text-lg);
  background: rgba(0, 0, 0, 0.6);
  padding: var(--space-xs) var(--space-sm);
  border-radius: var(--radius-md);
  backdrop-filter: blur(8px);
  border: 1px solid var(--gold-dark);
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .section-title {
    font-size: var(--text-2xl);
  }

  .carousel-info h3 {
    font-size: var(--text-xl);
  }

  .carousel-info {
    padding: var(--space-lg) var(--space-md);
  }

  :deep(.el-carousel) {
    height: 300px !important;
  }
}
</style>
