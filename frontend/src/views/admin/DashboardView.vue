<template>
  <div class="dashboard-view">
    <div class="dashboard-header">
      <div>
        <h1 class="page-title">数据概览</h1>
        <p class="page-subtitle">系统运营关键指标统计</p>
      </div>
      <div class="header-chips">
        <span class="chip">近7天新增 {{ stats.new_users_7d || 0 }}</span>
        <span class="chip">30天活跃 {{ stats.active_users_30d || 0 }}</span>
      </div>
    </div>

    <el-row :gutter="12" class="stats-cards">
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card users">
          <div class="stat-icon"><el-icon :size="34"><User /></el-icon></div>
          <div class="stat-content">
            <p class="stat-label">总用户数</p>
            <p class="stat-value">{{ stats.total_users || 0 }}</p>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card movies">
          <div class="stat-icon"><el-icon :size="34"><Film /></el-icon></div>
          <div class="stat-content">
            <p class="stat-label">总电影数</p>
            <p class="stat-value">{{ stats.total_movies || 0 }}</p>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card ratings">
          <div class="stat-icon"><el-icon :size="34"><Star /></el-icon></div>
          <div class="stat-content">
            <p class="stat-label">总评分数</p>
            <p class="stat-value">{{ stats.total_ratings || 0 }}</p>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card active">
          <div class="stat-icon"><el-icon :size="34"><TrendCharts /></el-icon></div>
          <div class="stat-content">
            <p class="stat-label">30天活跃用户</p>
            <p class="stat-value">{{ stats.active_users_30d || 0 }}</p>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="12" class="charts-row">
      <el-col :xs="24" :lg="16">
        <el-card class="chart-card line-chart-card">
          <template #header>
            <div class="card-header">
              <h3>近7天用户增长</h3>
              <el-tag type="success">+{{ stats.new_users_7d || 0 }} 新用户</el-tag>
            </div>
          </template>
          <div class="chart-container">
            <div class="line-chart">
              <svg :viewBox="`0 0 ${CHART.width} ${CHART.height}`" class="line-svg">
                <defs>
                  <linearGradient id="lineGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" style="stop-color:#d4af37;stop-opacity:0.3" />
                    <stop offset="100%" style="stop-color:#d4af37;stop-opacity:0" />
                  </linearGradient>
                </defs>

                <line
                  :x1="CHART.paddingX"
                  :x2="CHART.width - CHART.paddingX"
                  :y1="CHART.height - CHART.paddingBottom"
                  :y2="CHART.height - CHART.paddingBottom"
                  class="baseline"
                />

                <path :d="getAreaPath()" fill="url(#lineGradient)" class="line-area" />
                <path
                  :d="getLinePath()"
                  fill="none"
                  stroke="#d4af37"
                  stroke-width="3"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  class="line-path"
                />

                <g v-for="(day, index) in stats.daily_new_users_7d" :key="day.date">
                  <circle :cx="getPointX(index)" :cy="getPointY(day.count)" r="5" fill="#d4af37" class="data-point" />
                  <text
                    :x="getPointX(index)"
                    :y="Math.max(getPointY(day.count) - 10, 12)"
                    text-anchor="middle"
                    fill="#ffe7a3"
                    class="data-label"
                  >
                    {{ day.count }}
                  </text>
                  <text
                    :x="getPointX(index)"
                    :y="CHART.height - 6"
                    text-anchor="middle"
                    fill="#cfd8e6"
                    class="axis-label"
                  >
                    {{ formatDate(day.date) }}
                  </text>
                </g>
              </svg>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="8">
        <el-card class="chart-card rank-chart-card">
          <template #header>
            <div class="card-header">
              <h3>热门电影 TOP 10</h3>
            </div>
          </template>
          <div class="hot-movies-list">
            <div v-for="(movie, index) in stats.hot_movies" :key="movie.id" class="hot-movie-item">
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

  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { Film, Star, TrendCharts, User } from '@element-plus/icons-vue'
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

const CHART = {
  width: 1200,
  height: 300,
  paddingX: 22,
  paddingTop: 22,
  paddingBottom: 34
}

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

const getPointX = (index) => {
  const dataLength = stats.value.daily_new_users_7d.length
  if (dataLength <= 1) return CHART.width / 2
  const step = (CHART.width - CHART.paddingX * 2) / (dataLength - 1)
  return CHART.paddingX + step * index
}

const getPointY = (count) => {
  const maxCount = Math.max(...stats.value.daily_new_users_7d.map((d) => d.count), 1)
  const value = (count / maxCount) * (CHART.height - CHART.paddingTop - CHART.paddingBottom)
  return CHART.height - CHART.paddingBottom - value
}

const getLinePath = () => {
  const data = stats.value.daily_new_users_7d
  if (data.length === 0) return ''
  const points = data.map((day, index) => `${getPointX(index)},${getPointY(day.count)}`)
  return `M ${points.join(' L ')}`
}

const getAreaPath = () => {
  const data = stats.value.daily_new_users_7d
  if (data.length === 0) return ''
  const points = data.map((day, index) => `${getPointX(index)},${getPointY(day.count)}`)
  const startX = getPointX(0)
  const endX = getPointX(data.length - 1)
  const bottomY = CHART.height - CHART.paddingBottom
  return `M ${startX},${bottomY} L ${points.join(' L ')} L ${endX},${bottomY} Z`
}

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
  max-width: none;
  margin: 0 auto;
  padding: 2px 4px 0;
}

.dashboard-header {
  margin-bottom: 12px;
  padding: 16px 18px;
  border-radius: var(--radius-xl);
  border: 1px solid var(--cinema-silver);
  background: linear-gradient(160deg, rgba(31, 31, 31, 0.88), rgba(20, 20, 20, 0.76));
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 10px;
}

.page-title {
  margin: 0 0 4px;
  font-family: var(--font-display);
  font-size: 42px;
  color: var(--text-gold);
}

.page-subtitle {
  margin: 0;
  color: var(--text-secondary);
}

.header-chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.chip {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(212, 175, 55, 0.3);
  color: #e7d28a;
  font-size: 12px;
  background: rgba(212, 175, 55, 0.1);
}

.stats-cards {
  margin-bottom: 10px;
}

.stat-card {
  min-height: 102px;
  margin-bottom: 0;
  padding: 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--cinema-silver);
  background: linear-gradient(145deg, rgba(31, 31, 31, 0.9), rgba(20, 20, 20, 0.8));
  transition: transform var(--transition-base), border-color var(--transition-base), box-shadow var(--transition-base);
}

.stat-card:hover {
  transform: translateY(-1px);
  border-color: var(--gold-muted);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.24);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.stat-card.users .stat-icon {
  background: rgba(103, 194, 58, 0.18);
  color: #67c23a;
}

.stat-card.movies .stat-icon {
  background: rgba(64, 158, 255, 0.18);
  color: #409eff;
}

.stat-card.ratings .stat-icon {
  background: rgba(245, 108, 108, 0.18);
  color: #f56c6c;
}

.stat-card.active .stat-icon {
  background: rgba(212, 175, 55, 0.22);
  color: var(--gold-primary);
}

.stat-label {
  margin: 0 0 6px;
  color: var(--text-secondary);
  font-size: 13px;
}

.stat-value {
  margin: 0;
  font-family: var(--font-body);
  font-size: 38px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.charts-row {
  margin-bottom: 10px;
}

.chart-card {
  width: 100%;
  border-radius: var(--radius-xl);
  border: 1px solid var(--cinema-silver);
  background: linear-gradient(160deg, rgba(31, 31, 31, 0.92), rgba(20, 20, 20, 0.82));
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.24);
}

.chart-card :deep(.el-card__header) {
  border-bottom: 1px solid var(--cinema-silver);
  padding: 10px 14px;
}

.line-chart-card :deep(.el-card__body) {
  padding: 8px 10px 8px;
}

.rank-chart-card :deep(.el-card__body) {
  max-height: 420px;
  overflow-y: auto;
  padding: 8px 10px 10px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.card-header h3 {
  margin: 0;
  font-size: var(--text-lg);
  color: var(--text-primary);
}

.chart-container {
  padding-top: 2px;
}

.line-chart {
  width: 100%;
  height: 300px;
}

.line-svg {
  width: 100%;
  height: 100%;
  max-width: none;
}

.baseline {
  stroke: rgba(212, 175, 55, 0.26);
  stroke-width: 1;
}

.line-path {
  filter: drop-shadow(0 0 4px rgba(212, 175, 55, 0.45));
}

.data-point {
  transition: all var(--transition-fast);
}

.data-point:hover {
  r: 7;
  filter: drop-shadow(0 0 7px rgba(212, 175, 55, 0.78));
}

.data-label {
  font-size: 12px;
  font-weight: 700;
  opacity: 1;
}

.axis-label {
  font-size: 11px;
  fill: #cfd8e6;
}

.hot-movies-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-right: 2px;
}

.hot-movie-item {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: 8px 10px;
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.06);
  background: rgba(255, 255, 255, 0.02);
  transition: all var(--transition-base);
}

.hot-movie-item:hover {
  border-color: var(--gold-muted);
  background: rgba(212, 175, 55, 0.08);
}

.movie-rank {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  background: var(--cinema-silver);
  color: var(--text-secondary);
}

.movie-rank.rank-1 {
  background: var(--gold-primary);
  color: var(--cinema-black);
}

.movie-rank.rank-2 {
  background: #c0c0c0;
  color: #1a1a1a;
}

.movie-rank.rank-3 {
  background: #cd7f32;
  color: #fff;
}

.movie-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text-primary);
  font-size: var(--text-sm);
}

.rating-tag-content {
  display: flex;
  align-items: center;
  gap: 4px;
}

@media (max-width: 768px) {
  .dashboard-view {
    padding: 0;
  }

  .dashboard-header {
    padding: 12px 14px;
    margin-bottom: 10px;
  }

  .page-title {
    font-size: 32px;
  }

  .stats-cards,
  .charts-row {
    margin-bottom: 8px;
  }

  .stat-card {
    min-height: 96px;
    padding: 12px;
  }

  .stat-icon {
    width: 44px;
    height: 44px;
  }

  .stat-value {
    font-size: 30px;
  }

  .line-chart {
    height: 260px;
  }

  .rank-chart-card :deep(.el-card__body) {
    max-height: none;
    overflow: visible;
  }

}
</style>
