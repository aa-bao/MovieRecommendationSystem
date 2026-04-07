<template>
  <div class="movie-card-wrapper">
    <div class="movie-cover" @click="handleClick">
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

      <div class="rating-badge" v-if="showRating && movie.rating && movie.rating.average_rating > 0">
        <el-icon class="star-icon"><Star /></el-icon>
        <span class="rating-text">{{ movie.rating.average_rating.toFixed(2) }}</span>
        <div class="rating-glow"></div>
      </div>

      <div class="hover-overlay">
        <div class="overlay-content">
          <div class="overlay-background"></div>
          <el-icon class="play-icon"><VideoPlay /></el-icon>
          <span class="overlay-text">查看详情</span>
        </div>
      </div>
    </div>

    <div class="movie-info" @click="handleClick">
      <div class="info-top">
        <h3 class="movie-title">{{ displayTitle }}</h3>
        <p v-if="secondaryInfo" class="movie-subtitle">{{ secondaryInfo }}</p>
      </div>
      <div class="info-meta">
        <p v-if="shortDescription" class="movie-description" :title="movie.description">{{ shortDescription }}</p>
        <div class="info-tags" v-if="displayGenres.length > 0">
          <span
            v-for="(genre, index) in displayGenres.slice(0, 1)"
            :key="index"
            class="info-tag"
          >
            {{ genre }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { defineComponent, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Picture, Star, VideoPlay } from '@element-plus/icons-vue'
import { useImageUrl } from '../composables/useImageUrl'

export default defineComponent({
  name: 'MovieCard',
  components: {
    Picture,
    Star,
    VideoPlay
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
    const { getImageUrl } = useImageUrl()

    const displayTitle = computed(() => {
      return props.movie.title_cn || props.movie.title_en || '未知电影'
    })

    const secondaryInfo = computed(() => {
      const rawActors = (props.movie.actors || '').trim()
      const actorParts = rawActors
        .split(/[，,、/|]|\s+/)
        .map(item => item.trim())
        .filter(Boolean)
      const actors = actorParts.slice(0, 3).join(' ')
      const year = props.movie.release_year ? String(props.movie.release_year) : ''

      if (actors && year) return `${actors} · ${year}`
      if (actors) return actors
      if (year) return year
      if (!props.movie.title_cn || !props.movie.title_en) return ''
      return props.movie.title_cn === props.movie.title_en ? '' : props.movie.title_en
    })

    const displayGenres = computed(() => {
      if (Array.isArray(props.movie.genres)) return props.movie.genres
      if (typeof props.movie.genres === 'string') {
        return props.movie.genres
          .split(/[\/,，、|]/)
          .map(item => item.trim())
          .filter(Boolean)
      }
      return []
    })

    const shortDescription = computed(() => {
      const desc = (props.movie.description || '').trim()
      if (!desc) return ''
      return desc.length > 30 ? `${desc.slice(0, 30)}…` : desc
    })

    const coverImage = computed(() => {
      return getImageUrl(props.movie.poster_image || props.movie.banner_image)
    })

    const handleClick = () => {
      router.push(`/movies/${props.movie.id}`)
    }

    return {
      displayTitle,
      secondaryInfo,
      displayGenres,
      shortDescription,
      coverImage,
      handleClick
    }
  }
})
</script>

<style scoped>
.movie-card-wrapper {
  position: relative;
  padding: var(--space-xs);
  cursor: pointer;
  transition: all var(--transition-smooth);
  display: flex;
  flex-direction: column;
  transform-style: preserve-3d;
}

.movie-card-wrapper:hover {
  transform: translateY(-8px) scale(1.01);
}

.movie-cover {
  position: relative;
  width: 100%;
  padding-top: 140%;
  overflow: hidden;
  background: #1a1a1a;
  border-radius: var(--radius-lg);
  box-shadow: 0 14px 28px rgba(0, 0, 0, 0.38);
}

.cover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.06) 0%, transparent 55%);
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

.movie-card-wrapper:hover .movie-poster {
  transform: scale(1.08);
  filter: brightness(1.05);
}

.movie-cover::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 48%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.16), transparent);
  transform: skewX(-24deg);
  transition: left 0.6s;
  pointer-events: none;
  z-index: 2;
}

.movie-card-wrapper:hover .movie-cover::before {
  left: 150%;
}

.no-cover {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #232323 0%, #141414 100%);
  color: #90959c;
  z-index: 2;
}

.no-cover .el-icon {
  opacity: 0.45;
  margin-bottom: var(--space-sm);
}

.no-cover-text {
  font-size: var(--text-sm);
  opacity: 0.75;
}

.rating-badge {
  position: absolute;
  top: var(--space-sm);
  right: var(--space-sm);
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-xs) var(--space-sm);
  background: rgba(18, 18, 18, 0.92);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: #d8bb7b;
  border-radius: 999px;
  font-size: var(--text-sm);
  font-weight: 700;
  border: 1px solid rgba(216, 187, 123, 0.3);
  z-index: 5;
  transition: all var(--transition-smooth);
}

.movie-card-wrapper:hover .rating-badge {
  background: rgba(18, 18, 18, 0.96);
  transform: scale(1.04);
}

.star-icon {
  font-size: 14px;
}

.rating-glow {
  display: none;
}

.hover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom, rgba(8, 8, 8, 0.2) 0%, rgba(8, 8, 8, 0.82) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--transition-smooth);
  z-index: 3;
}

.movie-card-wrapper:hover .hover-overlay {
  opacity: 1;
}

.overlay-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-md);
  color: #d8bb7b;
  transform: translateY(20px);
  transition: transform var(--transition-smooth);
  position: relative;
  z-index: 2;
}

.movie-card-wrapper:hover .overlay-content {
  transform: translateY(0);
}

.overlay-background {
  position: absolute;
  width: 112px;
  height: 112px;
  background: radial-gradient(circle, rgba(216, 187, 123, 0.2) 0%, transparent 70%);
  border-radius: 50%;
  z-index: 1;
}

.play-icon {
  font-size: 46px;
  filter: drop-shadow(0 0 18px rgba(216, 187, 123, 0.5));
  position: relative;
  z-index: 2;
}

.overlay-text {
  font-size: var(--text-sm);
  font-weight: 600;
  letter-spacing: 0.08em;
  position: relative;
  z-index: 2;
}

.movie-info {
  margin-top: 10px;
  padding: 0 4px 4px;
  background: transparent;
  border: none;
  text-align: left;
}

.info-top {
  margin-bottom: var(--space-sm);
}

.movie-title {
  font-family: var(--font-body);
  font-size: 22px;
  font-weight: 700;
  color: #ffffff;
  margin: 0;
  line-height: 1.35;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  min-height: 1.4em;
}

.movie-subtitle {
  margin: 4px 0 0;
  font-size: 13px;
  color: #7d8f83;
  line-height: 1.35;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.info-meta {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.movie-description {
  margin: 0;
  font-size: 12px;
  line-height: 1.5;
  color: #9298a1;
  text-align: left;
}

.info-tags {
  display: flex;
  gap: 6px;
}

.info-tag {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 22px;
  padding: 0 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  color: #e7eaee;
  background: #262c38;
  border: 1px solid #31394a;
}

@media (max-width: 768px) {
  .movie-card-wrapper:hover {
    transform: translateY(-8px) scale(1.01);
  }

  .play-icon {
    font-size: 40px;
  }

  .overlay-text {
    font-size: var(--text-xs);
    letter-spacing: 0.06em;
  }

  .movie-title {
    font-size: 18px;
  }
}

@media (max-width: 480px) {
  .movie-card-wrapper {
    padding: 0;
  }

  .movie-cover {
    border-radius: var(--radius-md);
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
