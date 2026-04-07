<template>
  <div class="recommendations-view">
    <div class="bg-layer"></div>
    <div class="bg-grid"></div>

    <div class="recommendations-container">
      <section class="hero-panel">
        <div class="hero-main">
          <div class="hero-badge">
            <el-icon><Star /></el-icon>
            <span>为你推荐</span>
          </div>
          <h1>今日看点已就绪</h1>
          <p>根据你的近期行为和评分偏好，系统为你筛选了更匹配的电影。</p>

          <div class="hero-actions">
            <el-button type="primary" @click="router.push('/movies')">
              去电影库逛逛
            </el-button>
          </div>
        </div>

        <div v-if="topMovie" class="spotlight-card" @click="router.push(`/movies/${topMovie.id}`)">
          <div class="spotlight-mask"></div>
          <img :src="getImageUrl(topMovie.poster_image || topMovie.banner_image)" :alt="topMovie.title_cn || topMovie.title_en" />
          <div class="spotlight-info">
            <span class="spotlight-label">今日推荐</span>
            <h3>{{ topMovie.title_cn || topMovie.title_en }}</h3>
            <p>{{ topMovie.director || '暂无导演信息' }}</p>
          </div>
        </div>
      </section>

      <section v-if="genreHints.length > 0" class="hints-panel">
        <span class="hints-title">偏好类型</span>
        <div class="hints-list">
          <span v-for="genre in genreHints" :key="genre" class="hint-chip">{{ genre }}</span>
        </div>
      </section>

      <section class="list-panel">
        <div class="list-header">
          <h2>推荐片单</h2>
        </div>

        <div
          v-if="formattedRecommendations.length > 0"
          class="recommend-grid"
        >
          <div v-for="movie in formattedRecommendations" :key="movie.id" class="recommend-item">
            <MovieCard :movie="movie" />
          </div>
        </div>

        <div v-else class="empty-wrap">
          <el-icon class="empty-icon"><VideoCamera /></el-icon>
          <h3>暂无推荐结果</h3>
          <p>先去浏览或评分几部电影，系统会生成更精准的推荐。</p>
          <el-button type="primary" @click="router.push('/movies')">开始浏览</el-button>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Star, VideoCamera } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import MovieCard from '@/components/MovieCard.vue'
import { useImageUrl } from '@/composables/useImageUrl'

const router = useRouter()
const userStore = useUserStore()
const { getImageUrl } = useImageUrl()

const formattedRecommendations = computed(() => {
  return userStore.recommendations.map((item) => ({
    id: item.movie_id || item.id,
    title_cn: item.title_cn || item.movie?.title_cn || '',
    title_en: item.title_en || item.movie?.title_en || '',
    poster_image: item.poster_image || item.movie?.poster_image || item.cover_image || '',
    banner_image: item.banner_image || item.movie?.banner_image || '',
    director: item.director || item.movie?.director || '',
    actors: item.actors || item.movie?.actors || '',
    description: item.description || item.movie?.description || '',
    release_year: item.release_year || item.movie?.release_year || '',
    genres: item.genres || item.movie?.genres || [],
    rating: item.rating || item.movie?.rating || { average_rating: item.avg_rating }
  }))
})

const topMovie = computed(() => formattedRecommendations.value[0] || null)

const genreHints = computed(() => {
  const counter = new Map()
  formattedRecommendations.value.forEach((movie) => {
    const genres = Array.isArray(movie.genres)
      ? movie.genres
      : typeof movie.genres === 'string'
        ? movie.genres.split(/[\/,，、|]/).map((x) => x.trim()).filter(Boolean)
        : []
    genres.forEach((genre) => counter.set(genre, (counter.get(genre) || 0) + 1))
  })
  return [...counter.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6)
    .map(([name]) => name)
})

onMounted(async () => {
  if (userStore.recommendations.length === 0) {
    await userStore.fetchRecommendations()
  }
})
</script>

<style scoped>
.recommendations-view {
  min-height: calc(100vh - 80px);
  padding-top: 80px;
  position: relative;
  overflow: hidden;
}

.bg-layer {
  position: fixed;
  inset: 0;
  background:
    radial-gradient(1300px 520px at 10% -10%, rgba(212, 175, 55, 0.18), transparent 65%),
    radial-gradient(900px 420px at 90% 0%, rgba(59, 86, 132, 0.2), transparent 60%),
    linear-gradient(180deg, rgba(10, 12, 18, 0.95), rgba(10, 10, 10, 0.98));
  z-index: 0;
}

.bg-grid {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
  background-size: 28px 28px;
  mask-image: radial-gradient(circle at center, rgba(0, 0, 0, 0.72), transparent 88%);
}

.recommendations-container {
  position: relative;
  z-index: 1;
  width: min(1380px, calc(100% - 32px));
  margin: 0 auto;
  padding: 18px 0 32px;
  display: grid;
  gap: 14px;
}

.hero-panel {
  display: grid;
  grid-template-columns: 1.52fr 1fr;
  gap: 12px;
  align-items: stretch;
  min-height: 200px;
}

.hero-main {
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: linear-gradient(155deg, rgba(30, 33, 44, 0.78), rgba(15, 17, 24, 0.86));
  border-radius: 18px;
  padding: 12px 14px;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: flex-start;
}

.hero-badge {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #f0d077;
  border: 1px solid rgba(240, 208, 119, 0.4);
  background: rgba(240, 208, 119, 0.08);
  border-radius: 999px;
  padding: 4px 10px;
}

.hero-main h1 {
  margin: 8px 0 6px;
  font-size: clamp(24px, 3.4vw, 40px);
  line-height: 1.08;
  color: #fff;
}

.hero-main p {
  margin: 0;
  color: #b8c1cf;
  line-height: 1.45;
}

.hero-actions {
  margin-top: 10px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.spotlight-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
  cursor: pointer;
  height: 200px;
}

.spotlight-card img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 28%;
  transition: transform 0.5s ease;
}

.spotlight-card:hover img {
  transform: scale(1.04);
}

.spotlight-mask {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(8, 8, 8, 0.08), rgba(8, 8, 8, 0.64));
  z-index: 1;
}

.spotlight-info {
  position: absolute;
  left: 14px;
  right: 14px;
  bottom: 14px;
  z-index: 2;
}

.spotlight-label {
  display: inline-block;
  background: rgba(240, 208, 119, 0.9);
  color: #191919;
  font-size: 12px;
  font-weight: 600;
  border-radius: 999px;
  padding: 3px 9px;
}

.spotlight-info h3 {
  margin: 8px 0 4px;
  color: #fff;
  font-size: 24px;
}

.spotlight-info p {
  margin: 0;
  color: #d5dbe6;
  font-size: 13px;
}

.hints-panel {
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  background: rgba(18, 20, 28, 0.84);
  padding: 12px 14px;
}

.hints-title {
  color: #cdd5e2;
  font-size: 12px;
}

.hints-list {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.hint-chip {
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  color: #f0d077;
  border: 1px solid rgba(240, 208, 119, 0.33);
  background: rgba(240, 208, 119, 0.09);
}

.list-panel {
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 16px;
  background: linear-gradient(160deg, rgba(28, 30, 38, 0.84), rgba(15, 16, 22, 0.94));
  padding: 14px;
}

.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  padding: 0 2px;
}

.list-header h2 {
  margin: 0;
  color: #f7f9fc;
  font-size: 22px;
}

.list-header span {
  font-size: 13px;
  color: #aab4c3;
}

.recommend-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 10px;
}

.recommend-item {
  min-width: 0;
}

.empty-wrap {
  min-height: 340px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  text-align: center;
}

.empty-icon {
  font-size: 42px;
  color: #f0d077;
}

.empty-wrap h3 {
  margin: 0;
  color: #fff;
}

.empty-wrap p {
  margin: 0;
  color: #b9c3d2;
}

@media (max-width: 980px) {
  .hero-panel {
    grid-template-columns: 1fr;
    min-height: unset;
  }

  .spotlight-card {
    height: 230px;
  }

  .hero-main {
    height: auto;
  }
}

@media (max-width: 760px) {
  .recommendations-container {
    width: calc(100% - 16px);
    gap: 10px;
    padding-top: 10px;
  }

  .hero-main {
    padding: 14px;
  }

  .metrics-row {
    grid-template-columns: 1fr;
  }

  .list-header h2 {
    font-size: 18px;
  }

  .recommend-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (max-width: 1080px) {
  .recommend-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .recommend-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
