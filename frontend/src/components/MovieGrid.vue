<template>
  <div class="movie-grid-wrapper">
    <div class="movie-grid">
      <el-row :gutter="20" justify="center">
        <el-col v-for="movie in movies" :key="movie.id" :xs="12" :sm="8" :md="6" :lg="4" :xl="4">
          <MovieCard :movie="movie" :show-rating="showRating" />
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
import MovieCard from './MovieCard.vue'

export default defineComponent({
  name: 'MovieGrid',
  components: {
    MovieCard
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
  justify-content: center;
}

.movie-grid {
  width: 100%;
  max-width: 1400px;
}

/* Add spacing between cards */
:deep(.el-col) {
  margin-bottom: var(--space-xl);
}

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
}
</style>
