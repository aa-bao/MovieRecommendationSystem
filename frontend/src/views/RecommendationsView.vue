<template>
  <div class="recommendations-view">
    <div class="container">
      <div class="page-header">
        <div class="header-content">
          <h1 class="page-title">为您推荐</h1>
          <p class="page-subtitle">基于您的观影偏好，我们为您精选了以下电影</p>
          <div v-if="cacheStatus" class="cache-info">
            <el-tag type="info" size="small">
              <el-icon><Clock /></el-icon>
              更新时间: {{ cacheStatus.latest_date }}
            </el-tag>
            <el-tag type="success" size="small">
              <el-icon><Model /></el-icon>
              模型: {{ cacheStatus.model_version }}
            </el-tag>
          </div>
        </div>
        <el-button type="primary" :icon="Refresh" @click="refreshRecommendations" :loading="userStore.loading"
          size="large">
          刷新推荐
        </el-button>
      </div>

      <div class="recommendations-content">
        <MovieGrid v-if="userStore.recommendations.length > 0" :movies="formattedRecommendations"
          :loading="userStore.loading" />
        <el-empty v-else description="暂无推荐，请尝试多浏览和评分电影以完善您的兴趣模型" :image-size="200">
          <el-button type="primary" @click="router.push('/movies')">去浏览电影</el-button>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Refresh, Clock, Model } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/user'
import { recommendationsApi } from '../api/recommendations'
import MovieGrid from '../components/MovieGrid.vue'

const router = useRouter()
const userStore = useUserStore()
const cacheStatus = ref(null)

// 格式化推荐数据以适配 MovieGrid 组件
const formattedRecommendations = computed(() => {
  return userStore.recommendations.map((item) => ({
    id: item.movie_id || item.id,
    title_cn: item.title_cn,
    title_en: item.title_en,
    poster_image: item.poster_image || item.cover_image,
    banner_image: item.banner_image,
    avg_rating: item.avg_rating
  }))
})

onMounted(async () => {
  if (userStore.recommendations.length === 0) {
    await userStore.fetchRecommendations()
  }
  // 获取缓存状态
  await fetchCacheStatus()
})

const refreshRecommendations = async () => {
  await userStore.fetchRecommendations()
  await fetchCacheStatus()
  ElMessage.success('推荐列表已更新')
}

const fetchCacheStatus = async () => {
  try {
    const response = await recommendationsApi.getCacheStatus()
    if (response.data.cache_info && response.data.cache_info.length > 0) {
      cacheStatus.value = response.data.cache_info[0]
    }
  } catch (error) {
    console.warn('无法获取缓存状态:', error)
  }
}
</script>

<style scoped>
.recommendations-view {
  min-height: calc(100vh - 80px);
  padding: var(--space-2xl) var(--space-xl);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: var(--space-2xl);
  padding-bottom: var(--space-lg);
  border-bottom: 1px solid var(--glass-border);
}

.header-content {
  flex: 1;
}

.page-title {
  font-family: var(--font-display);
  font-size: var(--text-4xl);
  color: var(--text-gold);
  margin: 0 0 var(--space-xs) 0;
  text-shadow: var(--glow-gold);
}

.page-subtitle {
  color: var(--text-secondary);
  font-size: var(--text-lg);
  margin: 0 0 var(--space-md) 0;
}

.cache-info {
  display: flex;
  gap: var(--space-sm);
  align-items: center;
}

.cache-info .el-tag {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
}

.recommendations-content {
  margin-top: var(--space-xl);
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-md);
  }
}
</style>
