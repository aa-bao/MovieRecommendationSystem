<template>
  <div class="ratings-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">评分与评论管理</h1>
        <p class="page-subtitle">管理和审核用户评分与评论</p>
      </div>
    </div>

    <!-- 筛选 -->
    <el-card class="filter-card">
      <el-form :inline="true">
        <el-form-item label="电影名称">
          <el-input
            v-model="filters.movie_name"
            placeholder="输入电影名称搜索"
            clearable
            @change="fetchRatings"
          />
        </el-form-item>

        <el-form-item label="用户名">
          <el-input
            v-model="filters.username"
            placeholder="输入用户名搜索"
            clearable
            @change="fetchRatings"
          />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 评论列表 -->
    <el-card class="table-card">
      <el-table
        :data="ratings"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="90" />

        <el-table-column prop="username" label="用户" width="130">
          <template #default="{ row }">
            <div class="user-cell">
              <el-icon><User /></el-icon>
              <span>{{ row.username }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="movie_title" label="电影" min-width="150">
          <template #default="{ row }">
            <div class="movie-cell">
              <el-icon><Film /></el-icon>
              <span>{{ row.movie_title }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="评分" width="180" align="center">
          <template #default="{ row }">
            <div v-if="row.rating > 0">
              <el-rate
                v-model="row.rating"
                disabled
                show-score
                score-template="{value}"
              />
            </div>
            <div v-else class="text-muted">未评分</div>
          </template>
        </el-table-column>

        <el-table-column prop="comment" label="评论内容" min-width="300">
          <template #default="{ row }">
            <span v-if="row.comment" class="comment-cell">{{ row.comment }}</span>
            <span v-else class="text-muted">无评论</span>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="发布时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchRatings"
          @current-change="fetchRatings"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { User, Film } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const ratings = ref([])

const filters = ref({
  movie_name: '',
  username: ''
})

const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

// 获取评论列表
const fetchRatings = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.page_size
    }

    if (filters.value.movie_name) {
      params.movie_name = filters.value.movie_name
    }
    if (filters.value.username) {
      params.username = filters.value.username
    }

    const response = await adminApi.getRatings(params)
    ratings.value = response.data.items
    pagination.value.total = response.data.total
  } catch (error) {
    console.error('Failed to fetch ratings:', error)
    ElMessage.error('获取评分列表失败')
  } finally {
    loading.value = false
  }
}

// 删除评论
const handleDelete = async (rating) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除该评分吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error'
      }
    )

    await adminApi.deleteRating(rating.id)
    ElMessage.success('删除成功')
    fetchRatings()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete rating:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '暂无'
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return '暂无'
  return date.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchRatings()
})
</script>

<style scoped>
.ratings-view {
  max-width: 1600px;
  margin: 0 auto;
  padding-top: 80px; /* 为导航栏留出空间 */
}

.page-header {
  margin-bottom: var(--space-xl);
}

.header-left {
  flex: 1;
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

.filter-card {
  margin-bottom: var(--space-xl);
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

.table-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

.table-card :deep(.el-card__body) {
  padding: 0;
}

.user-cell,
.movie-cell {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
}

.comment-cell {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.5;
}

.pagination-container {
  padding: var(--space-lg);
  display: flex;
  justify-content: flex-end;
}
.text-muted {
  color: var(--text-muted);
  font-size: var(--text-sm);
}
</style>
