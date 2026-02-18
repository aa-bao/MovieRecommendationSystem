<template>
  <div class="movie-card-wrapper">
    <el-card :body-style="{ padding: '0px' }" class="movie-card" @click="handleClick" shadow="hover">
      <!-- Cover Area -->
      <div class="movie-cover">
        <div class="cover-overlay"></div>
        <img
          v-if="movie.poster_image || movie.banner_image"
          :src="coverImage"
          :alt="movie.title_cn || movie.title_en"
          class="movie-poster"
        />
        <div v-else class="no-cover">
          <el-icon :size="48">
            <Picture />
          </el-icon>
          <span class="no-cover-text">暂无海报</span>
        </div>

        <!-- Rating Badge -->
        <div class="rating-badge" v-if="showRating && movie.rating && movie.rating.average_rating > 0">
          <el-icon class="star-icon"><Star /></el-icon>
          <span class="rating-text">{{ movie.rating.average_rating.toFixed(2) }}</span>
          <div class="rating-glow"></div>
        </div>

        <!-- Category Tags -->
        <div class="movie-tags" v-if="movie.categories && movie.categories.length > 0">
          <el-tag
            v-for="(category, index) in movie.categories.slice(0, 2)"
            :key="index"
            class="category-tag"
            size="small"
            effect="dark"
          >
            {{ category }}
          </el-tag>
        </div>

        <!-- Hover Overlay -->
        <div class="hover-overlay">
          <div class="overlay-content">
            <div class="overlay-background"></div>
            <el-icon class="play-icon"><VideoPlay /></el-icon>
            <span class="overlay-text">查看详情</span>
            <div class="overlay-decoration"></div>
          </div>
        </div>
      </div>

      <!-- Info Area -->
      <div class="movie-info">
        <div class="info-top">
          <h3 class="movie-title">{{ displayTitle }}</h3>
          <div class="title-decoration"></div>
        </div>

        <div class="info-meta">
          <div class="meta-row" v-if="movie.director">
            <span class="meta-item">
              <el-icon class="meta-icon"><User /></el-icon>
              <span class="meta-text">{{ movie.director }}</span>
            </span>
          </div>
          <div class="meta-row" v-if="movie.release_year">
            <span class="meta-item">
              <el-icon class="meta-icon"><Calendar /></el-icon>
              <span class="meta-text">{{ movie.release_year }}</span>
            </span>
          </div>
        </div>

        <div class="info-footer">
          <div class="footer-gradient"></div>
          <div class="footer-stars">
            <el-icon class="star-small"><Star /></el-icon>
            <el-icon class="star-small"><Star /></el-icon>
            <el-icon class="star-small"><Star /></el-icon>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { defineComponent, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Picture, Star, VideoPlay, User, Calendar } from '@element-plus/icons-vue'
import { useUserStore } from '../store/user'
import { useImageUrl } from '../composables/useImageUrl'

export default defineComponent({
  name: 'MovieCard',
  components: {
    Picture,
    Star,
    VideoPlay,
    User,
    Calendar
  },
  props: {
    movie: {
      type: Object,
      required: true
    },
    showRating: {
      type: Boolean,
      default: true
    }
  },
  setup(props) {
    const router = useRouter()
    const userStore = useUserStore()
    const { getImageUrl } = useImageUrl()

    const displayTitle = computed(() => {
      return props.movie.title_cn || props.movie.title_en || '未知电影'
    })

    const coverImage = computed(() => {
      return getImageUrl(props.movie.poster_image || props.movie.banner_image)
    })

    const handleClick = () => {
      if (userStore.loading === false) {
        userStore.trackBehavior(props.movie.id, 'click')
      }
      router.push(`/movies/${props.movie.id}`)
    }

    return {
      displayTitle,
      coverImage,
      handleClick
    }
  }
})
</script>

<style scoped>
/* ==================== Card Wrapper ==================== */
.movie-card-wrapper {
  position: relative;
  padding: var(--space-xs);
}

/* ==================== Card Base ==================== */
.movie-card {
  cursor: pointer;
  transition: all var(--transition-smooth);
  height: 100%;
  position: relative;
  overflow: visible;
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  transform-style: preserve-3d;
}

.movie-card:hover {
  transform: translateY(-12px) scale(1.02);
  border-color: var(--gold-primary);
  box-shadow: var(--shadow-card-hover), 0 0 40px rgba(212, 175, 55, 0.4);
}

.movie-card :deep(.el-card__body) {
  padding: 0;
}

/* ==================== Cover Area ==================== */
.movie-cover {
  position: relative;
  width: 100%;
  padding-top: 140%;
  overflow: hidden;
  background: var(--cinema-charcoal);
  border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}

.cover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.1) 0%, transparent 50%, rgba(212, 175, 55, 0.05) 100%);
  z-index: 1;
  pointer-events: none;
}

.movie-poster {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
  filter: brightness(0.95);
}

.movie-card:hover .movie-poster {
  transform: scale(1.1);
  filter: brightness(1.1);
}

/* Light Sweep Effect */
.movie-cover::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 50%;
  height: 100%;
  background: linear-gradient(90deg,
      transparent,
      rgba(212, 175, 55, 0.3),
      transparent);
  transform: skewX(-25deg);
  transition: left 0.6s;
  pointer-events: none;
  z-index: 2;
}

.movie-card:hover .movie-cover::before {
  left: 150%;
}

/* No Cover Placeholder */
.no-cover {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--cinema-silver) 0%, var(--cinema-charcoal) 100%);
  color: var(--gold-muted);
  z-index: 2;
}

.no-cover .el-icon {
  opacity: 0.4;
  margin-bottom: var(--space-sm);
}

.no-cover-text {
  font-size: var(--text-sm);
  opacity: 0.6;
  font-style: italic;
}

/* Rating Badge */
.rating-badge {
  position: absolute;
  top: var(--space-sm);
  right: var(--space-sm);
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-xs) var(--space-sm);
  background: rgba(10, 10, 10, 0.95);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  color: var(--gold-primary);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 700;
  border: 1px solid var(--gold-dark);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
  z-index: 5;
  transition: all var(--transition-smooth);
  overflow: hidden;
}

.rating-badge::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(212, 175, 55, 0.2) 0%, transparent 100%);
  opacity: 0;
  transition: opacity var(--transition-base);
}

.movie-card:hover .rating-badge {
  background: var(--gold-primary);
  color: var(--cinema-black);
  box-shadow: 0 0 25px rgba(212, 175, 55, 0.6);
  transform: scale(1.05);
}

.movie-card:hover .rating-badge::before {
  opacity: 1;
}

.star-icon {
  font-size: 14px;
  z-index: 1;
}

.rating-text {
  position: relative;
  z-index: 1;
}

.rating-glow {
  position: absolute;
  inset: -10px;
  background: radial-gradient(circle, rgba(212, 175, 55, 0.3) 0%, transparent 70%);
  z-index: 0;
  opacity: 0;
  transition: opacity var(--transition-base);
}

.movie-card:hover .rating-glow {
  opacity: 1;
}

/* Category Tags */
.movie-tags {
  position: absolute;
  bottom: var(--space-md);
  left: var(--space-md);
  right: var(--space-md);
  display: flex;
  gap: var(--space-xs);
  flex-wrap: wrap;
  z-index: 4;
}

.category-tag {
  background: rgba(10, 10, 10, 0.85) !important;
  border: 1px solid rgba(212, 175, 55, 0.3) !important;
  color: var(--gold-primary) !important;
  font-size: 11px;
  padding: var(--space-xs) var(--space-sm);
  border-radius: var(--radius-sm);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  transition: all var(--transition-base);
}

.movie-card:hover .category-tag {
  background: rgba(212, 175, 55, 0.15) !important;
  border-color: var(--gold-primary) !important;
  transform: scale(1.05);
}

/* Hover Overlay */
.hover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom,
      rgba(10, 10, 10, 0.3) 0%,
      rgba(10, 10, 10, 0.9) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--transition-smooth);
  z-index: 3;
}

.movie-card:hover .hover-overlay {
  opacity: 1;
}

.overlay-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-md);
  color: var(--gold-primary);
  transform: translateY(20px);
  transition: transform var(--transition-smooth);
  position: relative;
  z-index: 2;
}

.movie-card:hover .overlay-content {
  transform: translateY(0);
}

.overlay-background {
  position: absolute;
  width: 120px;
  height: 120px;
  background: radial-gradient(circle, rgba(212, 175, 55, 0.2) 0%, transparent 70%);
  border-radius: 50%;
  z-index: 1;
}

.play-icon {
  font-size: 48px;
  filter: drop-shadow(0 0 20px rgba(212, 175, 55, 0.6));
  position: relative;
  z-index: 2;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.8;
  }
}

.overlay-text {
  font-size: var(--text-sm);
  font-weight: 600;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  position: relative;
  z-index: 2;
}

.overlay-decoration {
  width: 60px;
  height: 2px;
  background: var(--gradient-gold);
  border-radius: var(--radius-full);
  box-shadow: var(--glow-gold);
  position: relative;
  z-index: 2;
}

/* ==================== Info Area ==================== */
.movie-info {
  padding: var(--space-lg) var(--space-md) var(--space-md);
  background: linear-gradient(to bottom,
      var(--cinema-gray) 0%,
      var(--cinema-dark) 100%);
  border-top: 2px solid var(--gold-dark);
  position: relative;
}

.info-top {
  margin-bottom: var(--space-md);
  text-align: center;
}

.movie-title {
  font-family: var(--font-body);
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-sm);
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  min-height: 2.8em;
  transition: color var(--transition-base);
}

.movie-card:hover .movie-title {
  color: var(--text-gold);
}

.title-decoration {
  width: 60px;
  height: 2px;
  background: var(--gradient-gold);
  margin: 0 auto;
  border-radius: var(--radius-full);
  opacity: 0.7;
}

.info-meta {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.meta-row {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  flex-wrap: wrap;
  justify-content: center;
}

.meta-item {
  display: inline-flex;
  align-items: center;
  gap: var(--space-xs);
  font-size: var(--text-xs);
  color: var(--text-secondary);
  padding: var(--space-xs) var(--space-sm);
  background: rgba(212, 175, 55, 0.08);
  border-radius: var(--radius-sm);
  border: 1px solid rgba(212, 175, 55, 0.2);
  transition: all var(--transition-base);
}

.movie-card:hover .meta-item {
  background: rgba(212, 175, 55, 0.15);
  border-color: var(--gold-muted);
  color: var(--text-gold);
  transform: translateY(-2px);
}

.meta-icon {
  font-size: 12px;
  color: var(--gold-muted);
  transition: color var(--transition-base);
}

.movie-card:hover .meta-icon {
  color: var(--gold-primary);
  transform: scale(1.1);
}

.meta-text {
  font-weight: 500;
}

.info-footer {
  position: relative;
  margin-top: var(--space-md);
  padding: var(--space-xs) 0 0;
}

.footer-gradient {
  height: 3px;
  background: var(--gradient-gold);
  border-radius: var(--radius-full);
  opacity: 0.6;
  margin-bottom: var(--space-xs);
}

.footer-stars {
  display: flex;
  justify-content: center;
  gap: var(--space-xs);
  opacity: 0.4;
  transition: opacity var(--transition-base);
}

.movie-card:hover .footer-stars {
  opacity: 0.7;
}

.star-small {
  font-size: 12px;
  color: var(--gold-muted);
}

/* ==================== Responsive ==================== */
@media (max-width: 768px) {
  .movie-card:hover {
    transform: translateY(-8px) scale(1.01);
  }

  .movie-title {
    font-size: var(--text-sm);
  }

  .play-icon {
    font-size: 40px;
  }

  .overlay-text {
    font-size: var(--text-xs);
    letter-spacing: 0.1em;
  }

  .meta-item {
    font-size: 11px;
    padding: var(--space-xs) var(--space-xs);
  }

  .movie-tags {
    bottom: var(--space-sm);
    left: var(--space-sm);
    right: var(--space-sm);
  }

  .category-tag {
    font-size: 10px;
    padding: 2px var(--space-xs);
  }
}

@media (max-width: 480px) {
  .movie-card-wrapper {
    padding: 0;
  }

  .movie-cover {
    border-radius: var(--radius-md) var(--radius-md) 0 0;
  }

  .rating-badge {
    font-size: 11px;
    padding: 2px var(--space-xs);
  }

  .play-icon {
    font-size: 32px;
  }
}
</style>
