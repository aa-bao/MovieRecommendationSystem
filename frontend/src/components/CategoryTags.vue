<template>
  <div class="category-tags">
    <h2 class="section-title">电影类型</h2>
    <div class="tags-container">
      <el-tag
        v-for="genre in genres"
        :key="genre"
        :type="selectedGenre === genre ? 'primary' : 'info'"
        :effect="selectedGenre === genre ? 'dark' : 'plain'"
        size="large"
        class="category-tag"
        @click="handleClick(genre)"
      >
        {{ genre }}
      </el-tag>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const props = defineProps({
  genres: {
    type: Array,
    required: true
  },
  selectedGenre: String
})

console.log('Genres:', props.genres)

const emit = defineEmits(['select'])

const router = useRouter()

const handleClick = (genre) => {
  emit('select', genre)
  router.push({
    path: '/movies',
    query: { genre }
  })
}
</script>

<style scoped>
.category-tags {
  margin-bottom: var(--space-2xl);
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 600;
  margin-bottom: var(--space-lg);
  color: var(--text-primary);
  position: relative;
  padding-left: var(--space-md);
}

.section-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 100%;
  background: var(--gradient-gold);
  border-radius: var(--radius-sm);
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-md);
}

.category-tag {
  cursor: pointer;
  padding: var(--space-sm) var(--space-lg);
  font-size: var(--text-base);
  font-weight: 500;
  transition: all var(--transition-base);
  background: var(--cinema-dark);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-md);
}

.category-tag:hover {
  transform: translateY(-4px);
  border-color: var(--gold-primary);
  box-shadow: var(--glow-gold);
}

/* 选中状态 */
.category-tag.el-tag--primary {
  background: var(--gradient-gold);
  border-color: var(--gold-primary);
  color: var(--cinema-black);
  font-weight: 600;
  box-shadow: var(--glow-gold);
}

/* 未选中状态 */
.category-tag.el-tag--info {
  background: var(--cinema-dark);
  border-color: var(--cinema-silver);
  color: var(--text-secondary);
}
</style>
