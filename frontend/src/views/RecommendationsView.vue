<template>
  <div class="recommendations-view">
    <div class="container">
      <div class="page-header">
        <div class="header-content">
          <h1 class="page-title">为您推荐</h1>
          <p class="page-subtitle">基于您的观影偏好，我们为您精选了以下电影</p>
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
import { onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/user'
import MovieGrid from '../components/MovieGrid.vue'

const router = useRouter()
const userStore = useUserStore()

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
})

const refreshRecommendations = async () => {
  await userStore.fetchRecommendations()
  ElMessage.success('推荐列表已更新')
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
  margin: 0;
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
