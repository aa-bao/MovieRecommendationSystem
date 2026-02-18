<template>
  <div class="movies-view">
    <!-- Page Banner -->
    <div class="page-banner">
      <div class="banner-content">
        <h1 class="page-title">电影大全</h1>
        <p class="page-subtitle">探索精彩电影世界，发现无限可能</p>
        <div class="banner-decoration"></div>
      </div>
    </div>

    <div class="container">
      <!-- Search and Filters -->
      <el-card class="filter-card">
        <div class="filter-header">
          <h3 class="filter-title">搜索与筛选</h3>
          <div class="filter-icon">
            <el-icon><Search /></el-icon>
          </div>
        </div>

        <el-row :gutter="24">
          <el-col :xs="24" :sm="12" :md="8" :lg="7">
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
                  <el-button
                    type="primary"
                    @click="handleSearch"
                    class="search-button"
                  >
                    搜索
                  </el-button>
                </template>
              </el-input>
            </div>
          </el-col>

          <el-col :xs="24" :sm="12" :md="6" :lg="5">
            <div class="select-wrapper">
              <el-select
                v-model="selectedCategory"
                placeholder="选择分类"
                clearable
                @change="handleSearch"
                style="width: 100%"
                class="category-select"
              >
                <el-option
                  v-for="category in categories"
                  :key="category"
                  :label="category"
                  :value="category"
                />
              </el-select>
            </div>
          </el-col>

          <el-col :xs="24" :sm="12" :md="6" :lg="5">
            <div class="select-wrapper">
              <el-select
                v-model="selectedYear"
                placeholder="选择年代"
                clearable
                @change="handleSearch"
                style="width: 100%"
                class="year-select"
              >
                <el-option
                  v-for="year in years"
                  :key="year"
                  :label="year"
                  :value="year"
                />
              </el-select>
            </div>
          </el-col>

          <el-col :xs="24" :sm="12" :md="6" :lg="7">
            <div class="rating-filter">
              <span class="label">最低评分:</span>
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

      <!-- Category Navigation -->
      <div class="category-nav">
        <el-tag
          v-for="category in categories"
          :key="category"
          :type="selectedCategory === category ? 'primary' : 'info'"
          effect="plain"
          @click="selectCategory(category)"
          class="category-tag"
        >
          {{ category }}
        </el-tag>
      </div>

      <!-- Movie Grid -->
      <MovieGrid
        :movies="moviesStore.movies"
        :loading="moviesStore.loading"
      />

      <!-- Pagination -->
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

const categories = ref([
  '动作', '喜剧', '剧情', '科幻', '恐怖', '爱情', '动画', '悬疑'
])

const years = ref([
  '2020年代', '2010年代', '2000年代', '90年代', '80年代', '更早'
])

onMounted(() => {
  // Check if category is in query params
  if (route.query.category) {
    selectedCategory.value = route.query.category
  }

  fetchMovies()
})

const fetchMovies = async () => {
  const params = {}

  if (searchQuery.value) {
    params.search = searchQuery.value
  }

  if (selectedCategory.value) {
    params.category = selectedCategory.value
  }

  if (selectedYear.value) {
    params.year = selectedYear.value
  }

  if (minRating.value > 0) {
    params.min_rating = minRating.value
  }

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

const selectCategory = (category) => {
  selectedCategory.value = category
  handleSearch()
}

// Watch for route query changes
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
  background: var(--cinema-black);
  padding-top: 80px; /* 为导航栏留出空间 */
}

/* ==================== 页面横幅 ==================== */
.page-banner {
  background: linear-gradient(135deg, var(--cinema-black) 0%, var(--cinema-dark) 50%, var(--cinema-gray) 100%);
  padding: var(--space-4xl) var(--space-xl);
  position: relative;
  overflow: hidden;
  border-bottom: 2px solid var(--gold-primary);
}

.page-banner::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 80%;
  height: 200%;
  background: radial-gradient(circle, rgba(212, 175, 55, 0.1) 0%, transparent 70%);
  transform: rotate(30deg);
}

.banner-content {
  max-width: 1600px;
  margin: 0 auto;
  position: relative;
  z-index: 2;
  text-align: center;
}

.page-title {
  font-family: var(--font-display);
  font-size: var(--text-5xl);
  font-weight: 700;
  background: var(--gradient-gold);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: var(--space-md);
  letter-spacing: 2px;
  text-shadow: 0 0 30px rgba(212, 175, 55, 0.3);
}

.page-subtitle {
  font-family: var(--font-accent);
  font-size: var(--text-xl);
  color: var(--text-secondary);
  margin-bottom: var(--space-xl);
  font-style: italic;
}

.banner-decoration {
  width: 120px;
  height: 3px;
  background: var(--gradient-gold);
  margin: 0 auto;
  border-radius: var(--radius-full);
  box-shadow: var(--glow-gold);
}

.container {
  max-width: 1600px;
  margin: 0 auto;
  padding: var(--space-4xl) var(--space-xl);
}

/* ==================== 筛选卡片 ==================== */
.filter-card {
  margin-bottom: var(--space-3xl);
  border: 1px solid var(--cinema-silver);
  background: var(--cinema-gray);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  position: relative;
  overflow: hidden;
  transform-style: preserve-3d;
  transition: all var(--transition-smooth);
}

.filter-card:hover {
  border-color: var(--gold-primary);
  box-shadow: var(--shadow-card-hover), 0 0 20px rgba(212, 175, 55, 0.2);
}

.filter-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--gradient-gold);
  box-shadow: 0 0 10px rgba(212, 175, 55, 0.5);
}

.filter-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-lg);
  padding: 0 var(--space-sm);
}

.filter-title {
  font-family: var(--font-display);
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text-primary);
  background: var(--gradient-gold);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 1px;
}

.filter-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(212, 175, 55, 0.1);
  border: 1px solid rgba(212, 175, 55, 0.2);
  border-radius: 50%;
  color: var(--gold-primary);
  transition: all var(--transition-base);
}

.filter-card:hover .filter-icon {
  background: rgba(212, 175, 55, 0.2);
  border-color: var(--gold-primary);
  transform: scale(1.1);
  box-shadow: 0 0 15px rgba(212, 175, 55, 0.4);
}

.filter-card :deep(.el-card__body) {
  padding: var(--space-xl);
}

/* ==================== 搜索输入框 ==================== */
.search-wrapper {
  position: relative;
}

.search-input {
  position: relative;
  border-radius: var(--radius-md);
}

.search-icon {
  color: var(--gold-muted);
  transition: all var(--transition-base);
  font-size: 18px;
}

.search-input:focus-within .search-icon {
  color: var(--gold-primary);
  transform: scale(1.1);
}

.search-button {
  background: var(--gradient-gold) !important;
  border: none !important;
  color: var(--cinema-black) !important;
  font-weight: 600 !important;
  border-radius: 0 var(--radius-md) var(--radius-md) 0 !important;
  padding: 0 var(--space-lg) !important;
  transition: all var(--transition-base);
}

.search-button:hover {
  transform: scale(1.05);
  box-shadow: 0 0 15px rgba(212, 175, 55, 0.4);
}

/* ==================== 分类选择器 ==================== */
.select-wrapper {
  position: relative;
}

.category-select,
.year-select {
  position: relative;
  border-radius: var(--radius-md);
}

.select-wrapper :deep(.el-select) {
  transition: all var(--transition-base);
}

.select-wrapper :deep(.el-select:hover) {
  --el-select-border-color: var(--gold-muted);
}

.select-wrapper :deep(.el-select:focus-within) {
  --el-select-border-color: var(--gold-primary);
  --el-select-input-focus-border-color: var(--gold-primary);
}

/* ==================== 评分筛选 ==================== */
.rating-filter {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.rating-filter .label {
  white-space: nowrap;
  font-size: var(--text-sm);
  color: var(--text-secondary);
  font-weight: 500;
}

:deep(.el-slider__runway) {
  background: var(--cinema-dark) !important;
}

:deep(.el-slider__bar) {
  background: var(--gradient-gold) !important;
}

:deep(.el-slider__button) {
  border: 2px solid var(--gold-primary) !important;
  background: var(--cinema-gray) !important;
}

:deep(.el-slider__button:hover) {
  box-shadow: var(--glow-gold) !important;
}

/* ==================== 分类导航 ==================== */
.category-nav {
  margin-bottom: var(--space-3xl);
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-md);
  justify-content: center;
}

.category-tag {
  padding: var(--space-sm) var(--space-lg);
  font-size: var(--text-sm);
  font-weight: 500;
  border-radius: var(--radius-full);
  transition: all var(--transition-base);
  border: 1px solid transparent;
}

.category-tag:hover {
  transform: translateY(-2px);
  box-shadow: var(--glow-gold);
}

:deep(.el-tag--primary) {
  background: var(--gradient-gold) !important;
  color: var(--cinema-black) !important;
  border-color: var(--gold-primary) !important;
  font-weight: 600;
}

:deep(.el-tag--info) {
  background: var(--cinema-gray) !important;
  color: var(--text-secondary) !important;
  border-color: var(--cinema-silver) !important;
}

:deep(.el-tag--info:hover) {
  background: var(--cinema-silver) !important;
  color: var(--gold-primary) !important;
  border-color: var(--gold-muted) !important;
}

/* ==================== 分页器 ==================== */
.pagination {
  margin-top: var(--space-3xl);
  display: flex;
  justify-content: center;
}

:deep(.el-pagination) {
  --el-pagination-button-disabled-bg-color: var(--cinema-dark);
  --el-pagination-button-bg-color: var(--cinema-gray);
  --el-pagination-text-color: var(--text-secondary);
  --el-pagination-button-color: var(--text-primary);
}

:deep(.el-pagination button) {
  background: var(--cinema-gray) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--cinema-silver) !important;
}

:deep(.el-pagination button:hover) {
  color: var(--gold-primary) !important;
  border-color: var(--gold-primary) !important;
}

:deep(.el-pager li) {
  background: var(--cinema-gray) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--cinema-silver) !important;
  margin: 0 var(--space-xs);
  border-radius: var(--radius-md);
}

:deep(.el-pager li:hover) {
  color: var(--gold-primary) !important;
  border-color: var(--gold-primary) !important;
}

:deep(.el-pager li.is-active) {
  background: var(--gradient-gold) !important;
  color: var(--cinema-black) !important;
  border-color: transparent !important;
  font-weight: 600;
}

/* ==================== 输入框和选择器 ==================== */
:deep(.el-input__wrapper) {
  background: var(--cinema-dark) !important;
  border: 1px solid var(--cinema-silver) !important;
}

:deep(.el-input__wrapper:hover) {
  border-color: var(--gold-muted) !important;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: var(--gold-primary) !important;
  box-shadow: var(--glow-gold) !important;
}

:deep(.el-select .el-input__wrapper) {
  background: var(--cinema-dark) !important;
}

:deep(.el-select-dropdown__item) {
  color: var(--text-primary) !important;
}

:deep(.el-select-dropdown__item.selected) {
  color: var(--gold-primary) !important;
  font-weight: 600;
}

/* ==================== 响应式 ==================== */
@media (max-width: 1200px) {
  .page-title {
    font-size: var(--text-4xl);
  }

  .container {
    padding: var(--space-3xl) var(--space-lg);
  }
}

@media (max-width: 768px) {
  .page-banner {
    padding: var(--space-3xl) var(--space-md);
  }

  .page-title {
    font-size: var(--text-3xl);
  }

  .page-subtitle {
    font-size: var(--text-base);
  }

  .container {
    padding: var(--space-2xl) var(--space-md);
  }

  .filter-card :deep(.el-card__body) {
    padding: var(--space-lg);
  }

  .rating-filter {
    flex-direction: column;
    align-items: flex-start;
  }

  .category-nav {
    gap: var(--space-sm);
  }

  .category-tag {
    padding: var(--space-xs) var(--space-md);
    font-size: var(--text-xs);
  }
}

@media (max-width: 480px) {
  .page-title {
    font-size: var(--text-2xl);
  }

  .banner-decoration {
    width: 80px;
  }

  .filter-card :deep(.el-card__body) {
    padding: var(--space-md);
  }
}
</style>
