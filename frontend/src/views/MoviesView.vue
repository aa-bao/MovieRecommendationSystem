<template>
  <div class="movies-view">
    <div class="cinema-noise"></div>
    <div class="cinema-vignette"></div>

    <section class="page-banner">
      <div class="banner-glow"></div>
      <div class="banner-content">
        <p class="eyebrow">CINEMA ARCHIVE</p>
        <h1 class="page-title">电影大全</h1>
        <p class="page-subtitle">探索高分经典与当季热门，在暗金影厅中发现下一部想看的电影。</p>
        <div class="banner-meta">
          <span class="meta-pill">共 {{ moviesStore.total || 0 }} 部</span>
          <span class="meta-pill">{{ selectedCategory || '全部类型' }}</span>
          <span class="meta-pill">评分 ≥ {{ minRating.toFixed(1) }}</span>
        </div>
      </div>
    </section>

    <div class="container">
      <el-card class="filter-card">
        <div class="filter-header">
          <h3 class="filter-title">搜索与筛选</h3>
          <div class="filter-icon">
            <el-icon><Search /></el-icon>
          </div>
        </div>

        <el-row :gutter="20" class="filter-grid">
          <el-col :xs="24" :sm="24" :md="10" :lg="9">
            <div class="search-wrapper">
              <el-input
                v-model="searchQuery"
                placeholder="搜索电影标题、导演、演员..."
                clearable
                @clear="handleSearch"
                @keyup.enter="handleSearch"
                class="search-input"
              >
                <template #prefix>
                  <el-icon class="search-icon"><Search /></el-icon>
                </template>
                <template #append>
                  <el-button type="primary" @click="handleSearch" class="search-button">搜索</el-button>
                </template>
              </el-input>
            </div>
          </el-col>

          <el-col :xs="24" :sm="12" :md="5" :lg="4">
            <div class="select-wrapper">
              <el-select
                v-model="selectedCategory"
                placeholder="选择分类"
                clearable
                @change="handleSearch"
                class="category-select"
              >
                <el-option v-for="genre in genres" :key="genre" :label="genre" :value="genre" />
              </el-select>
            </div>
          </el-col>

          <el-col :xs="24" :sm="12" :md="5" :lg="4">
            <div class="select-wrapper">
              <el-select
                v-model="selectedYear"
                placeholder="选择年代"
                clearable
                @change="handleSearch"
                class="year-select"
              >
                <el-option v-for="year in years" :key="year" :label="year" :value="year" />
              </el-select>
            </div>
          </el-col>

          <el-col :xs="24" :sm="24" :md="4" :lg="7">
            <div class="rating-filter">
              <span class="label">最低评分</span>
              <el-slider
                v-model="minRating"
                :min="0"
                :max="5"
                :step="0.5"
                show-input
                :show-input-controls="false"
                @change="handleSearch"
              />
            </div>
          </el-col>
        </el-row>
      </el-card>

      <div class="grid-shell">
        <MovieGrid :movies="moviesStore.movies" :loading="moviesStore.loading" />
      </div>

      <el-pagination
        v-if="moviesStore.totalPages > 1"
        v-model:current-page="moviesStore.currentPage"
        :page-size="moviesStore.pageSize"
        :total="moviesStore.total"
        layout="total, prev, pager, next, jumper"
        @current-change="handlePageChange"
        class="pagination"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import { useMoviesStore } from '@/store/movies'
import MovieGrid from '@/components/MovieGrid.vue'

const route = useRoute()
const moviesStore = useMoviesStore()

const searchQuery = ref('')
const selectedCategory = ref('')
const selectedYear = ref('')
const minRating = ref(0)

const genres = ref([
  '动作', '喜剧', '剧情', '科幻', '恐怖', '爱情', '动画', '悬疑'
])

const years = ref([
  '2020年代', '2010年代', '2000年代', '90年代', '80年代', '更早'
])

onMounted(() => {
  if (route.query.genre) {
    selectedCategory.value = route.query.genre
  }
  fetchMovies()
})

const fetchMovies = async () => {
  const params = {}
  if (searchQuery.value) params.search = searchQuery.value
  if (selectedCategory.value) params.category = selectedCategory.value
  if (selectedYear.value) params.year = selectedYear.value
  if (minRating.value > 0) params.min_rating = minRating.value
  await moviesStore.fetchMovies(params)
}

const handleSearch = () => {
  moviesStore.setPage(1)
  fetchMovies()
}

const handlePageChange = (page) => {
  moviesStore.setPage(page)
  fetchMovies()
}

watch(() => route.query.category, (newCategory) => {
  if (newCategory) {
    selectedCategory.value = newCategory
    handleSearch()
  }
})
</script>

<style scoped>
.movies-view {
  min-height: calc(100vh - 80px);
  background:
    radial-gradient(1200px 600px at 15% -10%, rgba(212, 175, 55, 0.12), transparent 60%),
    radial-gradient(1000px 500px at 90% -20%, rgba(255, 225, 130, 0.08), transparent 55%),
    linear-gradient(180deg, #0f0f0f 0%, #121212 34%, #101010 100%);
  padding-top: 80px;
  position: relative;
  overflow: hidden;
}

.cinema-noise {
  position: fixed;
  inset: 0;
  pointer-events: none;
  opacity: 0.06;
  background-image: radial-gradient(circle at 1px 1px, #fff 1px, transparent 0);
  background-size: 3px 3px;
  z-index: 0;
}

.cinema-vignette {
  position: fixed;
  inset: 0;
  pointer-events: none;
  background: radial-gradient(circle at 50% 35%, transparent 45%, rgba(0, 0, 0, 0.55) 100%);
  z-index: 0;
}

.page-banner {
  position: relative;
  padding: clamp(2.2rem, 4vw, 4rem) var(--space-xl);
  border-bottom: 1px solid rgba(212, 175, 55, 0.2);
  backdrop-filter: blur(2px);
  z-index: 1;
}

.banner-glow {
  position: absolute;
  inset: 0;
  background: linear-gradient(100deg, rgba(212, 175, 55, 0.08), transparent 40%, rgba(212, 175, 55, 0.06));
  pointer-events: none;
}

.banner-content {
  max-width: 1520px;
  margin: 0 auto;
  text-align: center;
  position: relative;
}

.eyebrow {
  margin: 0;
  letter-spacing: 0.22em;
  font-size: 12px;
  color: rgba(255, 226, 150, 0.76);
}

.page-title {
  margin: 8px 0 10px;
  font-family: var(--font-display);
  font-size: clamp(2rem, 4.8vw, 3.8rem);
  font-weight: 700;
  letter-spacing: 0.06em;
  background: linear-gradient(180deg, #fff3c1 0%, #d4af37 36%, #9a7921 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 8px 30px rgba(212, 175, 55, 0.28);
}

.page-subtitle {
  margin: 0 auto;
  max-width: 720px;
  color: var(--text-secondary);
  font-size: clamp(14px, 1.6vw, 18px);
  line-height: 1.7;
}

.banner-meta {
  margin-top: 16px;
  display: flex;
  gap: 10px;
  justify-content: center;
  flex-wrap: wrap;
}

.meta-pill {
  font-size: 12px;
  color: #e9d9a5;
  border: 1px solid rgba(212, 175, 55, 0.35);
  background: rgba(26, 26, 26, 0.74);
  padding: 6px 12px;
  border-radius: 999px;
}

.container {
  max-width: 1520px;
  margin: 0 auto;
  padding: var(--space-3xl) var(--space-xl) var(--space-4xl);
  position: relative;
  z-index: 1;
}

.filter-card {
  margin-bottom: var(--space-3xl);
  border: 1px solid rgba(212, 175, 55, 0.24);
  background: linear-gradient(180deg, rgba(28, 28, 28, 0.95), rgba(20, 20, 20, 0.96));
  border-radius: 16px;
  box-shadow: 0 12px 38px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 240, 198, 0.04);
  overflow: hidden;
}

.filter-card::before {
  content: '';
  display: block;
  height: 3px;
  background: linear-gradient(90deg, #7a5a19, #d4af37, #f5d57b, #d4af37, #7a5a19);
}

.filter-card :deep(.el-card__body) {
  padding: clamp(14px, 2.3vw, 22px);
}

.filter-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.filter-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.2rem;
  letter-spacing: 0.08em;
  color: #f0d88d;
}

.filter-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  border: 1px solid rgba(212, 175, 55, 0.35);
  display: grid;
  place-items: center;
  color: #d4af37;
  background: rgba(212, 175, 55, 0.08);
}

.filter-grid {
  row-gap: 14px;
}

.search-button {
  border: none !important;
  background: linear-gradient(180deg, #f4d579 0%, #d4af37 70%, #b38925 100%) !important;
  color: #161616 !important;
  font-weight: 700 !important;
}

.search-button:hover {
  filter: brightness(1.04);
}

.rating-filter {
  height: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
}

.rating-filter .label {
  white-space: nowrap;
  color: var(--text-secondary);
  font-size: 13px;
}

.grid-shell {
  padding: 4px;
  border-radius: 14px;
}

.pagination {
  margin-top: var(--space-3xl);
  display: flex;
  justify-content: center;
}

:deep(.el-input__wrapper),
:deep(.el-select .el-input__wrapper) {
  background: #171717 !important;
  border: 1px solid rgba(212, 175, 55, 0.2) !important;
  box-shadow: none !important;
}

:deep(.el-input__wrapper:hover),
:deep(.el-select .el-input__wrapper:hover) {
  border-color: rgba(212, 175, 55, 0.42) !important;
}

:deep(.el-input__wrapper.is-focus),
:deep(.el-select .el-input__wrapper.is-focus) {
  border-color: #d4af37 !important;
  box-shadow: 0 0 0 1px rgba(212, 175, 55, 0.22) !important;
}

:deep(.el-slider__runway) {
  background: #252525 !important;
}

:deep(.el-slider__bar) {
  background: linear-gradient(90deg, #9f7a24, #d4af37, #f3d57d) !important;
}

:deep(.el-slider__button) {
  border-color: #d4af37 !important;
  background: #171717 !important;
}

:deep(.el-pagination button),
:deep(.el-pager li) {
  background: #1a1a1a !important;
  color: var(--text-primary) !important;
  border: 1px solid rgba(212, 175, 55, 0.18) !important;
}

:deep(.el-pager li.is-active) {
  background: linear-gradient(180deg, #f4d579 0%, #d4af37 75%, #b38925 100%) !important;
  color: #151515 !important;
  border-color: transparent !important;
}

@media (max-width: 992px) {
  .container {
    padding: var(--space-2xl) var(--space-md) var(--space-3xl);
  }

  .rating-filter {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 768px) {
  .page-banner {
    padding: 2rem var(--space-md);
  }

  .banner-meta {
    justify-content: flex-start;
  }

  .banner-content {
    text-align: left;
  }
}
</style>
