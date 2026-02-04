<template>
  <div class="home-view">
    <!-- Hot Movies Carousel -->
    <MovieCarousel
      v-if="moviesStore.hotMovies.length > 0"
      :movies="moviesStore.hotMovies"
      title="今日热播"
    />

    <!-- Category Tags -->
    <div class="section">
      <CategoryTags
        :categories="categories"
        :selected-category="selectedCategory"
        @select="handleCategorySelect"
      />
    </div>

    <!-- Popular Ranking List (Top 10) -->
    <div class="section">
      <h2 class="section-title">电影 TOP</h2>
      <RankingList
        v-if="popularMovies.length > 0"
        :movies="popularMovies"
      />
      <el-skeleton v-else animated :rows="5" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import { useMoviesStore } from '@/store/movies'
import { recommendationsApi } from '@/api/recommendations'
import MovieCarousel from '@/components/MovieCarousel.vue'
import CategoryTags from '@/components/CategoryTags.vue'
import RankingList from '@/components/RankingList.vue'

const authStore = useAuthStore()
const moviesStore = useMoviesStore()

const categories = ref([
  '动作', '喜剧', '剧情', '科幻', '恐怖', '爱情', '动画', '悬疑'
])

const selectedCategory = ref('')
const popularMovies = ref([])

onMounted(async () => {
  // Fetch hot movies for carousel
  await moviesStore.fetchHotMovies(10)

  // Fetch popular movies for ranking list (Top 10)
  await fetchPopularMovies()
})

const fetchPopularMovies = async () => {
  try {
    // Get top 10 popular movies
    const response = await recommendationsApi.getPopular(10)
    // API returns flat structure with movie_id, need to convert to Movie type
    popularMovies.value = response.data.map((item) => ({
      id: item.movie_id,
      title_cn: item.title_cn,
      title_en: item.title_en,
      poster_image: item.poster_image || item.cover_image,
      banner_image: item.banner_image,
      avg_rating: item.avg_rating,
      release_year: item.release_year,
      description: item.description // Assuming description might be available or added
    }))
  } catch (error) {
    console.error('Failed to fetch popular movies:', error)
  }
}

const handleCategorySelect = (category) => {
  selectedCategory.value = category
}
</script>

<style scoped>
.home-view {
  max-width: 1600px;
  margin: 0 auto;
  padding: var(--space-2xl) var(--space-xl);
  min-height: calc(100vh - 80px);
}

.section {
  margin-bottom: var(--space-4xl);
  animation: fade-up 0.6s ease-out;
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 600;
  margin-bottom: var(--space-lg);
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-md);
  position: relative;
}

.section-title::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--gradient-gold);
  opacity: 0.3;
  margin-left: var(--space-md);
}

.section-actions {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

/* ==================== 刷新按钮 ==================== */
.el-button--primary {
  background: var(--gradient-gold) !important;
  border: none !important;
  padding: var(--space-sm) var(--space-lg);
  font-weight: 600;
}

.el-button--primary:hover {
  box-shadow: var(--glow-gold) !important;
}

/* ==================== 空状态 ==================== */
:deep(.el-empty) {
  padding: var(--space-4xl) 0;
}

:deep(.el-empty__description) {
  color: var(--text-muted) !important;
  margin-top: var(--space-lg);
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .home-view {
    padding: var(--space-lg) var(--space-md);
  }

  .section-title {
    font-size: var(--text-2xl);
  }

  .section {
    margin-bottom: var(--space-2xl);
  }
}
</style>
