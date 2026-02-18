<template>
  <div class="movie-grid-wrapper">
    <!-- Grid Header -->
    <div class="grid-header" v-if="movies.length > 0">
      <h3 class="grid-title">
        <el-icon class="title-icon"><Film /></el-icon>
        电影列表
      </h3>
      <p class="grid-subtitle">找到 {{ movies.length }} 部电影</p>
      <div class="header-decoration"></div>
    </div>

    <div class="movie-grid">
      <el-row :gutter="24" justify="center">
        <el-col v-for="movie in movies" :key="movie.id" :xs="12" :sm="8" :md="6" :lg="4" :xl="4">
          <div class="movie-item">
            <MovieCard :movie="movie" :show-rating="showRating" />
          </div>
        </el-col>
      </el-row>

      <el-empty v-if="movies.length === 0 && !loading" description="暂无电影" />

      <div v-if="loading" class="loading-container">
        <el-skeleton :rows="3" animated />
      </div>
    </div>
  </div>
</template>

<script>
import { defineComponent } from 'vue'
import { Film } from '@element-plus/icons-vue'
import MovieCard from './MovieCard.vue'

export default defineComponent({
  name: 'MovieGrid',
  components: {
    MovieCard,
    Film
  },
  props: {
    movies: {
      type: Array,
      required: true
    },
    loading: {
      type: Boolean,
      default: false
    },
    showRating: {
      type: Boolean,
      default: true
    }
  }
})
</script>

<style scoped>
.movie-grid-wrapper {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* ==================== 网格头部 ==================== */
.grid-header {
  text-align: center;
  margin-bottom: var(--space-2xl);
  padding: var(--space-xl) 0;
  position: relative;
}

.grid-title {
  font-family: var(--font-display);
  font-size: var(--text-3xl);
  font-weight: 700;
  background: var(--gradient-gold);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: var(--space-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-md);
}

.title-icon {
  font-size: var(--text-2xl);
  color: var(--gold-primary);
  filter: drop-shadow(0 0 10px rgba(212, 175, 55, 0.3));
}

.grid-subtitle {
  font-family: var(--font-accent);
  font-size: var(--text-lg);
  color: var(--text-secondary);
  font-style: italic;
  margin-bottom: var(--space-lg);
}

.header-decoration {
  width: 100px;
  height: 2px;
  background: var(--gradient-gold);
  margin: 0 auto;
  border-radius: var(--radius-full);
  box-shadow: var(--glow-gold);
  opacity: 0.7;
}

/* ==================== 网格布局 ==================== */
.movie-grid {
  width: 100%;
  max-width: 1400px;
}

.movie-item {
  position: relative;
  padding: var(--space-xs);
  transition: transform var(--transition-smooth);
}

.movie-item:hover {
  transform: translateY(-2px);
}

/* Add spacing between cards */
:deep(.el-col) {
  margin-bottom: var(--space-2xl);
}

/* ==================== 加载容器 ==================== */
.loading-container {
  padding: var(--space-xl);
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

/* ==================== 骨架屏样式 ==================== */
:deep(.el-skeleton) {
  --el-skeleton-color: var(--cinema-dark);
  --el-skeleton-to-color: var(--cinema-gray);
}

:deep(.el-skeleton__p) {
  background: var(--cinema-dark);
}

:deep(.el-skeleton__p::after) {
  background: linear-gradient(90deg,
      var(--cinema-dark) 25%,
      var(--cinema-gray) 37%,
      var(--cinema-dark) 63%);
}

/* ==================== 空状态 ==================== */
:deep(.el-empty) {
  padding: var(--space-4xl) 0;
}

:deep(.el-empty__description) {
  color: var(--text-muted) !important;
  margin-top: var(--space-lg);
}

/* ==================== 响应式调整 ==================== */
@media (max-width: 768px) {
  .loading-container {
    padding: var(--space-lg);
  }

  .grid-title {
    font-size: var(--text-2xl);
  }

  .grid-subtitle {
    font-size: var(--text-base);
  }

  :deep(.el-col) {
    margin-bottom: var(--space-xl);
  }
}

@media (max-width: 480px) {
  .grid-header {
    padding: var(--space-lg) 0;
  }

  .grid-title {
    font-size: var(--text-xl);
    gap: var(--space-sm);
  }

  .title-icon {
    font-size: var(--text-lg);
  }

  .grid-subtitle {
    font-size: var(--text-sm);
  }

  .header-decoration {
    width: 80px;
  }
}
</style>
