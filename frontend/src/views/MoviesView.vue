<template>
  <div class="movies-view">
    <div class="container">
      <!-- Search and Filters -->
      <el-card class="filter-card">
        <el-row :gutter="16">
          <el-col :xs="24" :sm="12" :md="8">
            <el-input
              v-model="searchQuery"
              placeholder="搜索电影标题、导演、演员..."
              clearable
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-col>

          <el-col :xs="24" :sm="12" :md="6">
            <el-select
              v-model="selectedCategory"
              placeholder="选择分类"
              clearable
              @change="handleSearch"
              style="width: 100%"
            >
              <el-option
                v-for="category in categories"
                :key="category"
                :label="category"
                :value="category"
              />
            </el-select>
          </el-col>

          <el-col :xs="24" :sm="24" :md="10">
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
const minRating = ref(0)

const categories = ref([
  '动作', '喜剧', '剧情', '科幻', '恐怖', '爱情', '动画', '悬疑'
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
  padding: var(--space-2xl) var(--space-xl);
}

.container {
  max-width: 1600px;
  margin: 0 auto;
}

/* ==================== 筛选卡片 ==================== */
.filter-card {
  margin-bottom: var(--space-2xl);
  border: 1px solid var(--cinema-silver);
  background: var(--cinema-gray);
}

.filter-card :deep(.el-card__body) {
  padding: var(--space-lg);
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

/* ==================== 分页器 ==================== */
.pagination {
  margin-top: var(--space-2xl);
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
@media (max-width: 768px) {
  .movies-view {
    padding: var(--space-lg) var(--space-md);
  }

  .filter-card :deep(.el-card__body) {
    padding: var(--space-md);
  }

  .rating-filter {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
