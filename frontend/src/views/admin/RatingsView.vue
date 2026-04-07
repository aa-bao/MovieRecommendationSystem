<template>
  <div class="ratings-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">内容审核中心</h1>
        <p class="page-subtitle">审核用户评分与评论，支持批量通过与不通过</p>
      </div>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true">
        <el-form-item label="电影名">
          <el-input v-model="filters.movie_name" placeholder="输入电影名搜索" clearable @change="refreshList" />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input v-model="filters.username" placeholder="输入用户名搜索" clearable @change="refreshList" />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="评论关键词" clearable @change="refreshList" />
        </el-form-item>
        <el-form-item label="审核状态">
          <el-select v-model="filters.review_status" placeholder="全部" clearable style="width: 140px" @change="refreshList">
            <el-option label="已通过" value="approved" />
            <el-option label="未通过" value="rejected" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <div class="batch-actions">
        <el-button
          type="success"
          size="small"
          :disabled="selectedIds.length === 0"
          @click="handleBatchModerate('approve')"
        >
          批量通过
        </el-button>
        <el-button
          type="warning"
          size="small"
          :disabled="selectedIds.length === 0"
          @click="handleBatchModerate('reject')"
        >
          批量不通过
        </el-button>
        <span class="batch-tip">已选择 {{ selectedIds.length }} 条</span>
      </div>

      <el-table
        :data="ratings"
        v-loading="loading"
        stripe
        style="width: 100%"
        @selection-change="onSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="id" label="ID" width="80" />

        <el-table-column prop="username" label="用户" width="130">
          <template #default="{ row }">
            <div class="user-cell">
              <el-icon><User /></el-icon>
              <span>{{ row.username }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="movie_title" label="电影" min-width="160">
          <template #default="{ row }">
            <div class="movie-cell">
              <el-icon><Film /></el-icon>
              <span>{{ row.movie_title }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="评分" width="170" align="center">
          <template #default="{ row }">
            <div v-if="row.rating > 0">
              <el-rate v-model="row.rating" disabled show-score score-template="{value}" />
            </div>
            <span v-else class="text-muted">未评分</span>
          </template>
        </el-table-column>

        <el-table-column prop="comment" label="评论内容" min-width="320">
          <template #default="{ row }">
            <span v-if="row.comment" class="comment-cell">{{ row.comment }}</span>
            <span v-else class="text-muted">无评论</span>
          </template>
        </el-table-column>

        <el-table-column label="审核状态" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="statusType(row.review_status)" size="small">
              {{ statusText(row.review_status) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="发布时间" width="170">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <div class="row-actions">
              <el-button type="success" size="small" @click="moderateOne(row, 'approve')">通过</el-button>
              <el-button type="warning" size="small" @click="moderateOne(row, 'reject')">不通过</el-button>
              <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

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
import { onMounted, ref } from 'vue'
import { Film, User } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const ratings = ref([])
const selectedIds = ref([])

const filters = ref({
  movie_name: '',
  username: '',
  keyword: '',
  review_status: ''
})

const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

const statusText = (status) => {
  if (status === 'rejected') return '未通过'
  return '已通过'
}

const statusType = (status) => {
  if (status === 'rejected') return 'danger'
  return 'success'
}

const buildParams = () => {
  const params = {
    page: pagination.value.page,
    page_size: pagination.value.page_size
  }
  if (filters.value.movie_name) params.movie_name = filters.value.movie_name
  if (filters.value.username) params.username = filters.value.username
  if (filters.value.keyword) params.keyword = filters.value.keyword
  if (filters.value.review_status) params.review_status = filters.value.review_status
  return params
}

const fetchRatings = async () => {
  loading.value = true
  try {
    const response = await adminApi.getRatings(buildParams())
    ratings.value = response.data.items || []
    pagination.value.total = response.data.total || 0
    selectedIds.value = []
  } catch (error) {
    console.error('Failed to fetch ratings:', error)
    ElMessage.error('获取评论列表失败')
  } finally {
    loading.value = false
  }
}

const refreshList = async () => {
  pagination.value.page = 1
  await fetchRatings()
}

const onSelectionChange = (rows) => {
  selectedIds.value = rows.map((row) => row.id)
}

const moderateOne = async (row, action) => {
  try {
    await adminApi.moderateRating(row.id, action)
    ElMessage.success(action === 'reject' ? '已设为不通过' : '已通过评论')
    await fetchRatings()
  } catch (error) {
    console.error('Failed to moderate rating:', error)
    ElMessage.error('审核操作失败')
  }
}

const handleBatchModerate = async (action) => {
  if (selectedIds.value.length === 0) return
  try {
    await adminApi.batchModerateRatings(selectedIds.value, action)
    ElMessage.success(action === 'reject' ? '批量不通过完成' : '批量通过完成')
    await fetchRatings()
  } catch (error) {
    console.error('Failed to batch moderate ratings:', error)
    ElMessage.error('批量审核失败')
  }
}

const handleDelete = async (rating) => {
  try {
    await ElMessageBox.confirm('确定要删除该评分吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    await adminApi.deleteRating(rating.id)
    ElMessage.success('删除成功')
    await fetchRatings()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete rating:', error)
      ElMessage.error('删除失败')
    }
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '--'
  const date = new Date(dateStr)
  return Number.isNaN(date.getTime()) ? '--' : date.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchRatings()
})
</script>

<style scoped>
.ratings-view {
  max-width: 100%;
}

.batch-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.batch-tip {
  margin-left: 6px;
  color: var(--text-muted);
  font-size: 12px;
}

.user-cell,
.movie-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.comment-cell {
  max-width: 320px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.5;
}

.row-actions {
  display: flex;
  gap: 6px;
}

.text-muted {
  color: var(--text-muted);
}
</style>
