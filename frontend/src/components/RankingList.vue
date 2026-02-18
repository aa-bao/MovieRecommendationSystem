<template>
  <div class="ranking-list">
    <div class="ranking-item" v-for="(movie, index) in movies" :key="movie.id" @click="goToDetail(movie.id)">
      <div class="rank-number" :class="{ 'top-3': index < 3 }">
        {{ index + 1 }}
      </div>
      
      <div class="movie-content">
        <div class="movie-poster">
          <img :src="getImageUrl(movie.poster_image || movie.banner_image)" :alt="movie.title_cn" loading="lazy" />
        </div>
        
        <div class="movie-info">
          <h3 class="movie-title">{{ movie.title_cn || movie.title_en }}</h3>
          <div class="movie-meta">
            <span class="year" v-if="movie.release_year">{{ movie.release_year }}</span>
            <div class="rating" v-if="movie.rating && movie.rating.average_rating > 0">
              <el-icon><StarFilled /></el-icon>
              <span>{{ movie.rating.average_rating.toFixed(2) }}</span>
            </div>
          </div>
          <div class="movie-desc" v-if="movie.description">
            {{ movie.description }}
          </div>
        </div>
        
        <div class="action-area">
            <el-button type="primary" plain round size="small">查看详情</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { StarFilled } from '@element-plus/icons-vue'
import { useImageUrl } from '@/composables/useImageUrl'

const props = defineProps({
  movies: {
    type: Array,
    required: true,
    default: () => []
  }
})

const router = useRouter()
const { getImageUrl } = useImageUrl()

const goToDetail = (id) => {
  router.push(`/movies/${id}`)
}
</script>

<style scoped>
.ranking-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.ranking-item {
  display: flex;
  align-items: center;
  padding: var(--space-md);
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
}

.ranking-item:hover {
  background: var(--cinema-charcoal);
  border-color: var(--gold-primary);
  transform: translateX(8px);
  box-shadow: var(--shadow-card-hover);
}

.rank-number {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 700;
  width: 80px;
  text-align: center;
  color: var(--text-muted);
  font-style: italic;
  margin-right: var(--space-md);
  flex-shrink: 0;
}

.rank-number.top-3 {
  color: var(--gold-primary);
  text-shadow: 0 0 20px rgba(212, 175, 55, 0.4);
}

.movie-content {
  display: flex;
  align-items: center;
  flex: 1;
  gap: var(--space-lg);
}

.movie-poster {
  width: 80px;
  height: 120px;
  border-radius: var(--radius-md);
  overflow: hidden;
  flex-shrink: 0;
  position: relative;
}

.movie-poster img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-base);
}

.ranking-item:hover .movie-poster img {
  transform: scale(1.1);
}

.movie-info {
  flex: 1;
  min-width: 0; /* Enable truncation */
}

.movie-title {
  font-family: var(--font-display);
  font-size: var(--text-xl);
  color: var(--text-primary);
  margin: 0 0 var(--space-xs) 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ranking-item:hover .movie-title {
  color: var(--text-gold);
}

.movie-meta {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  margin-bottom: var(--space-sm);
  color: var(--text-secondary);
  font-size: var(--text-sm);
}

.rating {
  display: flex;
  align-items: center;
  gap: 4px;
  color: var(--gold-primary);
  font-weight: bold;
}

.movie-desc {
  color: var(--text-muted);
  font-size: var(--text-sm);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.action-area {
  margin-left: auto;
  padding-left: var(--space-md);
  opacity: 0;
  transform: translateX(-10px);
  transition: all var(--transition-base);
}

.ranking-item:hover .action-area {
  opacity: 1;
  transform: translateX(0);
}

@media (max-width: 768px) {
  .rank-number {
    font-size: 2rem;
    width: 40px;
    margin-right: var(--space-sm);
  }

  .movie-poster {
    width: 60px;
    height: 90px;
  }
  
  .movie-desc, .action-area {
    display: none;
  }
  
  .movie-title {
    font-size: var(--text-base);
  }
}
</style>
