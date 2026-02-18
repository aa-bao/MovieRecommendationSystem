<template>
  <div class="dashboard-view">
    <div class="dashboard-header">
      <h1 class="page-title">数据概览</h1>
      <p class="page-subtitle">系统运营数据统计</p>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-cards">
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card users">
          <div class="stat-icon">
            <el-icon :size="40"><User /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">总用户数</p>
            <p class="stat-value">{{ stats.total_users || 0 }}</p>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card movies">
          <div class="stat-icon">
            <el-icon :size="40"><Film /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">总电影数</p>
            <p class="stat-value">{{ stats.total_movies || 0 }}</p>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card ratings">
          <div class="stat-icon">
            <el-icon :size="40"><Star /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">总评论数</p>
            <p class="stat-value">{{ stats.total_ratings || 0 }}</p>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card active">
          <div class="stat-icon">
            <el-icon :size="40"><TrendCharts /></el-icon>
          </div>
          <div class="stat-content">
            <p class="stat-label">30天活跃用户</p>
            <p class="stat-value">{{ stats.active_users_30d || 0 }}</p>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="charts-row">
      <!-- 用户增长趋势 -->
      <el-col :xs="24" :lg="16">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <h3>近7天用户增长</h3>
              <el-tag type="success">+{{ stats.new_users_7d || 0 }} 新用户</el-tag>
            </div>
          </template>
          <div class="chart-container">
            <div class="bar-chart">
              <div
                v-for="day in stats.daily_new_users_7d"
                :key="day.date"
                class="bar-item"
              >
                <div
                  class="bar"
                  :style="{ height: `${getBarHeight(day.count)}%` }"
                >
                  <span class="bar-value">{{ day.count }}</span>
                </div>
                <span class="bar-label">{{ formatDate(day.date) }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 热门电影 TOP 10 -->
      <el-col :xs="24" :lg="8">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <h3>热门电影 TOP 10</h3>
            </div>
          </template>
          <div class="hot-movies-list">
            <div
              v-for="(movie, index) in stats.hot_movies"
              :key="movie.id"
              class="hot-movie-item"
            >
              <span class="movie-rank" :class="`rank-${index + 1}`">{{ index + 1 }}</span>
              <span class="movie-title">{{ movie.title_cn || movie.title_en }}</span>
              <el-tag size="small" type="warning">
                <div class="rating-tag-content">
                  <el-icon><Star /></el-icon>
                  <span>{{ movie.rating?.average_rating?.toFixed(2) || '0.00' }}</span>
                </div>
              </el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <el-card class="quick-actions">
      <template #header>
        <h3>快捷操作</h3>
      </template>
      <div class="actions-grid">
        <el-button type="primary" :icon="Plus" @click="$router.push('/admin/movies')">
          添加电影
        </el-button>
        <el-button type="success" :icon="User" @click="$router.push('/admin/users')">
          用户管理
        </el-button>
        <el-button type="warning" :icon="ChatDotSquare" @click="$router.push('/admin/ratings')">
          评论审核
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { User, Film, Star, TrendCharts, Plus, ChatDotSquare } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'

const stats = ref({
  total_users: 0,
  total_movies: 0,
  total_ratings: 0,
  active_users_30d: 0,
  new_users_7d: 0,
  daily_new_users_7d: [],
  hot_movies: []
})

const loading = ref(false)

// 获取统计数据
const fetchStats = async () => {
  loading.value = true
  try {
    const response = await adminApi.getAdminStats()
    stats.value = response.data
  } catch (error) {
    console.error('Failed to fetch stats:', error)
    ElMessage.error('获取统计数据失败')
  } finally {
    loading.value = false
  }
}

// 计算柱状图高度
const getBarHeight = (count) => {
  const maxCount = Math.max(...stats.value.daily_new_users_7d.map(d => d.count), 1)
  return (count / maxCount) * 100
}

// 格式化日期
const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.dashboard-view {
  max-width: 1600px;
  margin: 0 auto;
  padding-top: 80px; /* 为导航栏留出空间 */
}

.dashboard-header {
  margin-bottom: var(--space-2xl);
}

.page-title {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  font-weight: 700;
  color: var(--text-gold);
  margin: 0 0 var(--space-xs) 0;
}

.page-subtitle {
  color: var(--text-muted);
  margin: 0;
}

/* ==================== 统计卡片 ==================== */
.stats-cards {
  margin-bottom: var(--space-2xl);
}

.stat-card {
  background: var(--cinema-dark);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  display: flex;
  align-items: center;
  gap: var(--space-md);
  transition: all var(--transition-base);
  margin-bottom: var(--space-md);
}

.stat-card:hover {
  border-color: var(--gold-primary);
  box-shadow: var(--glow-gold);
  transform: translateY(-2px);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-card.users .stat-icon {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.stat-card.movies .stat-icon {
  background: rgba(230, 162, 60, 0.2);
  color: #e6a23c;
}

.stat-card.ratings .stat-icon {
  background: rgba(245, 108, 108, 0.2);
  color: #f56c6c;
}

.stat-card.active .stat-icon {
  background: rgba(64, 158, 255, 0.2);
  color: #409eff;
}

.stat-content {
  flex: 1;
}

.stat-label {
  color: var(--text-muted);
  font-size: var(--text-sm);
  margin: 0 0 var(--space-xs) 0;
}

.stat-value {
  font-size: var(--text-3xl);
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
  font-family: var(--font-display);
}

/* ==================== 图表区域 ==================== */
.charts-row {
  margin-bottom: var(--space-2xl);
}

.chart-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  box-shadow: var(--shadow-card);
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: var(--text-lg);
}

/* ==================== 柱状图 ==================== */
.chart-container {
  padding: var(--space-lg) 0;
}

.bar-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 240px;
  gap: var(--space-md);
}

.bar-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-sm);
}

.bar {
  width: 100%;
  max-width: 50px;
  background: linear-gradient(180deg, var(--gold-primary) 0%, var(--gold-muted) 100%);
  border-radius: var(--radius-sm) var(--radius-sm) 0 0;
  position: relative;
  transition: all var(--transition-base);
  min-height: 4px;
}

.bar:hover {
  filter: brightness(1.2);
  transform: scaleY(1.05);
}

.bar-value {
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-gold);
}

.bar-label {
  font-size: var(--text-xs);
  color: var(--text-muted);
}

/* ==================== 热门电影 ==================== */
.hot-movies-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.hot-movie-item {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-sm);
  background: var(--cinema-dark);
  border-radius: var(--radius-md);
  transition: all var(--transition-base);
}

.hot-movie-item:hover {
  background: var(--cinema-charcoal);
}

.movie-rank {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: var(--text-sm);
  background: var(--cinema-silver);
  color: var(--text-muted);
}

.movie-rank.rank-1 {
  background: var(--gold-primary);
  color: var(--cinema-black);
}

.movie-rank.rank-2 {
  background: #c0c0c0;
  color: var(--cinema-black);
}

.movie-rank.rank-3 {
  background: #cd7f32;
  color: white;
}

.movie-title {
  flex: 1;
  color: var(--text-primary);
  font-size: var(--text-sm);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rating-tag-content {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* ==================== 快捷操作 ==================== */
.quick-actions {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

.quick-actions :deep(.el-card__header) {
  border-bottom-color: var(--cinema-silver);
}

.actions-grid {
  display: flex;
  gap: var(--space-md);
  flex-wrap: wrap;
}

.actions-grid .el-button {
  padding: var(--space-md) var(--space-xl);
  font-weight: 600;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .stat-card {
    margin-bottom: var(--space-sm);
  }

  .bar-chart {
    height: 180px;
  }

  .actions-grid {
    flex-direction: column;
  }

  .actions-grid .el-button {
    width: 100%;
  }
}
</style>
