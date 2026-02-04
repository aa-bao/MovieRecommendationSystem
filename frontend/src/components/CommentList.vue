<template>
  <div class="comment-list">
    <h3 class="section-title">评论 ({{ comments.length }})</h3>

    <div v-if="comments.length === 0" class="empty-state">
      <el-empty description="暂无评论，快来抢沙发吧~" />
    </div>

    <div v-else class="comments">
      <div
        v-for="comment in paginatedComments"
        :key="comment.id"
        class="comment-item"
      >
        <div class="comment-header">
          <div class="user-info">
            <el-avatar :size="40" :src="comment.user?.avatar">
              {{ comment.user?.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <div class="user-meta">
              <span class="username">{{ comment.user?.username || '匿名用户' }}</span>
              <span class="timestamp" v-if="comment.create_time">
                {{ formatTimestamp(comment.create_time) }}
              </span>
            </div>
          </div>
        </div>

        <div class="comment-content">
          {{ comment.content || '用户没有填写评论' }}
        </div>
      </div>

      <el-pagination
        v-if="totalPages > 1"
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="comments.length"
        layout="prev, pager, next"
        small
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Star } from '@element-plus/icons-vue'

const props = defineProps({
  comments: {
    type: Array,
    required: true
  },
  pageSize: {
    type: Number,
    default: 10
  }
})

const currentPage = ref(1)

const totalPages = computed(() => Math.ceil(props.comments.length / props.pageSize))

const paginatedComments = computed(() => {
  const start = (currentPage.value - 1) * props.pageSize
  const end = start + props.pageSize
  return props.comments.slice(start, end)
})

const handlePageChange = (page) => {
  currentPage.value = page
}

const formatTimestamp = (timestamp) => {
  const date = new Date(timestamp * 1000)
  const now = new Date()
  const diff = now.getTime() - date.getTime()

  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days > 0) return `${days}天前`

  const hours = Math.floor(diff / (1000 * 60 * 60))
  if (hours > 0) return `${hours}小时前`

  const minutes = Math.floor(diff / (1000 * 60))
  if (minutes > 0) return `${minutes}分钟前`

  return '刚刚'
}
</script>

<style scoped>
.comment-list {
  margin-top: var(--space-2xl);
}

.user-meta {
  display: flex;
  flex-direction: column;
}

.timestamp {
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 600;
  margin-bottom: var(--space-lg);
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.section-title::before {
  content: '"';
  color: var(--gold-primary);
  font-size: var(--text-3xl);
  line-height: 1;
}

.empty-state {
  padding: var(--space-3xl) 0;
}

/* ==================== 评论列表 ==================== */
.comments {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.comment-item {
  padding: var(--space-lg);
  background: var(--cinema-dark);
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
}

.comment-item:hover {
  border-color: var(--gold-muted);
  box-shadow: var(--shadow-card);
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-md);
  flex-wrap: wrap;
  gap: var(--space-sm);
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.user-info :deep(.el-avatar) {
  background: var(--gradient-gold);
  color: var(--cinema-black);
  font-weight: 600;
  border: 2px solid var(--gold-primary);
}

.username {
  font-weight: 600;
  color: var(--text-gold);
  font-size: var(--text-base);
}

/* ==================== 评论内容 ==================== */
.comment-content {
  color: var(--text-secondary);
  line-height: 1.8;
  margin-bottom: var(--space-md);
  font-size: var(--text-sm);
  padding: var(--space-md);
  background: var(--cinema-gray);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--gold-primary);
}

/* ==================== 评论页脚 ==================== */
.comment-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: var(--text-xs);
  color: var(--text-muted);
  flex-wrap: wrap;
  gap: var(--space-sm);
}

.like-count {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  color: var(--gold-primary);
  font-weight: 500;
}

/* ==================== 分页器 ==================== */
:deep(.el-pagination) {
  margin-top: var(--space-xl);
  justify-content: center;
}

:deep(.el-pager li) {
  background: var(--cinema-dark) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--cinema-silver) !important;
  border-radius: var(--radius-md) !important;
  margin: 0 var(--space-xs);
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

:deep(.el-pagination button) {
  background: var(--cinema-dark) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--cinema-silver) !important;
  border-radius: var(--radius-md) !important;
}

:deep(.el-pagination button:hover) {
  color: var(--gold-primary) !important;
  border-color: var(--gold-primary) !important;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .comment-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .comment-content {
    padding: var(--space-sm);
  }
}
</style>
