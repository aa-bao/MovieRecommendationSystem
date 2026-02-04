<template>
  <el-card :body-style="{ padding: '0px' }" class="movie-card" @click="handleClick" shadow="hover">
    <div class="movie-cover">
      <img v-if="movie.poster_image || movie.banner_image" :src="coverImage" :alt="movie.title_cn || movie.title_en" />
      <div v-else class="no-cover">
        <el-icon :size="48">
          <Picture />
        </el-icon>
      </div>
      <div class="rating-badge" v-if="showRating && movie.avg_rating > 0">
        <el-icon>
          <Star />
        </el-icon>
        {{ movie.avg_rating.toFixed(1) }}
      </div>
    </div>
    <div class="movie-info">
      <h3 class="movie-title">{{ displayTitle }}</h3>
      <p class="movie-meta" v-if="movie.director">
        导演: {{ movie.director }}
      </p>
      <p class="movie-meta" v-if="movie.release_year">
        {{ movie.release_year }}
      </p>
    </div>
  </el-card>
</template>

<script>
import { defineComponent, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { useImageUrl } from '../composables/useImageUrl'

export default defineComponent({
  name: 'MovieCard',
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
      // Track click behavior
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
.movie-card {
  cursor: pointer;
  transition: all var(--transition-base);
  height: 100%;
  position: relative;
  overflow: hidden;
  background: var(--cinema-gray);
  border: 1px solid transparent;
}

.movie-card:hover {
  transform: translateY(-8px);
  border-color: var(--gold-primary);
  box-shadow: var(--shadow-card-hover), var(--glow-gold);
}

.movie-card :deep(.el-card__body) {
  padding: 0;
}

/* ==================== 封面区域 ==================== */
.movie-cover {
  position: relative;
  width: 100%;
  padding-top: 150%;
  /* 2:3 aspect ratio */
  overflow: hidden;
  background: var(--cinema-charcoal);
}

.movie-cover::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--gradient-overlay);
  opacity: 0;
  transition: opacity var(--transition-base);
  pointer-events: none;
}

.movie-card:hover .movie-cover::after {
  opacity: 1;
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

.movie-card:hover .movie-cover img {
  transform: scale(1.08);
}

/* 光扫效果 */
.movie-cover::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 50%;
  height: 100%;
  background: linear-gradient(90deg,
      transparent,
      rgba(212, 175, 55, 0.15),
      transparent);
  transform: skewX(-25deg);
  transition: left 0.6s;
  pointer-events: none;
  z-index: 1;
}

.movie-card:hover .movie-cover::before {
  left: 150%;
}

/* ==================== 无封面占位 ==================== */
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

.no-cover .el-icon {
  opacity: 0.5;
}

/* ==================== 评分徽章 ==================== */
.rating-badge {
  position: absolute;
  top: var(--space-sm);
  right: var(--space-sm);
  background: rgba(10, 10, 10, 0.85);
  backdrop-filter: blur(8px);
  color: var(--gold-primary);
  padding: var(--space-xs) var(--space-sm);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  border: 1px solid var(--gold-dark);
  z-index: 2;
  transition: all var(--transition-base);
}

.movie-card:hover .rating-badge {
  background: var(--gold-primary);
  color: var(--cinema-black);
  box-shadow: var(--glow-gold);
}

.rating-badge .el-icon {
  font-size: 16px;
}

/* ==================== 信息区域 ==================== */
.movie-info {
  padding: var(--space-md);
  background: var(--cinema-gray);
  position: relative;
  z-index: 2;
}

.movie-title {
  font-family: var(--font-body);
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--space-xs) 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: color var(--transition-base);
}

.movie-card:hover .movie-title {
  color: var(--text-gold);
}

.movie-meta {
  font-size: var(--text-sm);
  color: var(--text-muted);
  margin: var(--space-xs) 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.movie-meta:last-child {
  margin-bottom: 0;
}
</style>
