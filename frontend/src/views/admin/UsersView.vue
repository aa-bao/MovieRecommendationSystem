<template>
  <div class="users-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">用户管理</h1>
        <p class="page-subtitle">管理系统用户和权限</p>
      </div>
    </div>

    <!-- 搜索和筛选 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="搜索用户">
          <el-input v-model="filters.search" placeholder="输入用户名搜索" clearable @change="fetchUsers">
            <template #prefix>
              <el-icon>
                <Search />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="用户类型">
          <el-select v-model="filters.is_admin" placeholder="全部" clearable @change="fetchUsers">
            <el-option label="管理员" :value="true" />
            <el-option label="普通用户" :value="false" />
          </el-select>
        </el-form-item>

        <el-form-item label="状态">
          <el-select v-model="filters.is_active" placeholder="全部" clearable @change="fetchUsers">
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 用户列表 -->
    <el-card class="table-card">
      <el-table :data="users" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" min-width="150" />

        <el-table-column label="角色" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.is_admin" type="warning" effect="dark">
              管理员
            </el-tag>
            <el-tag v-else type="info">普通用户</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '激活' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="ratings_count" label="评论数" width="100" align="center" />
        <el-table-column prop="behaviors_count" label="行为数" width="100" align="center" />

        <el-table-column prop="register_time" label="注册时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.register_time) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button v-if="!row.is_admin" type="primary" size="small" @click="handleSetAdmin(row)"
                :disabled="row.id === currentUserId">
                设为管理员
              </el-button>
              <el-button v-if="row.is_active" type="warning" size="small" @click="handleToggleStatus(row)"
                :disabled="row.id === currentUserId">
                禁用
              </el-button>
              <el-button v-else type="success" size="small" @click="handleToggleStatus(row)">
                激活
              </el-button>
              <el-button type="danger" size="small" @click="handleDelete(row)" :disabled="row.id === currentUserId">
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination :current-page="pagination.page" @update:current-page="handlePageChange"
          :page-size="pagination.page_size" @update:page-size="handleSizeChange" :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total" layout="total, sizes, prev, pager, next, jumper" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
const currentUserId = computed(() => authStore.user?.id)

const loading = ref(false)
const users = ref([])

const filters = ref({
  search: '',
  is_admin: undefined,
  is_active: undefined
})

const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

// 获取用户列表
const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.page_size,
      ...filters.value
    }

    // 移除空值
    Object.keys(params).forEach(key => {
      if (params[key] === undefined || params[key] === '') {
        delete params[key]
      }
    })

    const response = await adminApi.getUsers(params)
    users.value = response.data.items
    pagination.value.total = response.data.total
  } catch (error) {
    console.error('Failed to fetch users:', error)
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

// 分页处理函数
const handlePageChange = (val) => {
  pagination.value.page = val
  fetchUsers()
}

const handleSizeChange = (val) => {
  pagination.value.page_size = val
  fetchUsers()
}

// 设为管理员
const handleSetAdmin = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要将用户 "${user.username}" 设为管理员吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await adminApi.updateUser(user.id, { is_admin: true })
    ElMessage.success('操作成功')
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to update user:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 切换用户状态
const handleToggleStatus = async (user) => {
  const action = user.is_active ? '禁用' : '激活'
  try {
    await ElMessageBox.confirm(
      `确定要${action}用户 "${user.username}" 吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await adminApi.updateUser(user.id, { is_active: !user.is_active })
    ElMessage.success(`${action}成功`)
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to update user:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 删除用户
const handleDelete = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 "${user.username}" 吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error'
      }
    )

    await adminApi.deleteUser(user.id)
    ElMessage.success('删除成功')
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete user:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr || dateStr === 'Invalid Date') return '暂无'
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return '暂无'
  return date.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.users-view {
  max-width: 1600px;
  margin: 0 auto;
  padding-top: 80px; /* 为导航栏留出空间 */
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.search-card {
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

.table-card :deep(.el-table) {
  background: transparent;
}

.table-card :deep(.el-table__row) {
  background: var(--cinema-dark);
}

.table-card :deep(.el-table__row--striped) {
  background: var(--cinema-charcoal);
}

.table-card :deep(.el-table__row:hover) {
  background: rgba(212, 175, 55, 0.1) !important;
}

.table-card :deep(.el-table th) {
  background: var(--cinema-silver);
  color: var(--text-primary);
}

.table-card :deep(.el-table td) {
  border-color: var(--cinema-silver);
}

.pagination-container {
  padding: var(--space-lg);
  display: flex;
  justify-content: flex-end;
}

.pagination-container :deep(.el-pagination) {
  color: var(--text-secondary);
}

.pagination-container :deep(.el-pagination .el-pager li),
.pagination-container :deep(.el-pagination button) {
  background: var(--cinema-dark);
  border-color: var(--cinema-silver);
}

.pagination-container :deep(.el-pagination .el-pager li.active) {
  background: var(--gold-primary);
  color: var(--cinema-black);
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
