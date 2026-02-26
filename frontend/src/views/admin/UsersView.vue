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
          <el-select
            v-model="filters.is_admin"
            placeholder="全部"
            clearable
            @change="fetchUsers"
            style="width: 120px"
          >
            <el-option label="管理员" :value="true" />
            <el-option label="普通用户" :value="false" />
          </el-select>
        </el-form-item>

        <el-form-item label="状态">
          <el-select
            v-model="filters.is_active"
            placeholder="全部"
            clearable
            @change="fetchUsers"
            style="width: 120px"
          >
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 用户列表 -->
    <el-card class="table-card">
      <el-table :data="users" v-loading="loading" stripe style="width: 100%" size="small">
        <el-table-column prop="id" label="ID" width="60" sortable />

        <el-table-column label="头像" width="70" align="center">
          <template #default="{ row }">
            <el-avatar :size="36" :src="getImageUrl(row.avatar)">
              {{ row.username?.charAt(0).toUpperCase() }}
            </el-avatar>
          </template>
        </el-table-column>

        <el-table-column prop="username" label="用户名" min-width="100" show-overflow-tooltip />

        <el-table-column label="角色" width="90" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_admin" type="warning" effect="dark" size="small">
              管理员
            </el-tag>
            <el-tag v-else type="info" size="small">普通用户</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '激活' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="ratings_count" label="评论数" width="80" align="center" sortable />
        <el-table-column prop="watch_count" label="观看数" width="80" align="center" sortable />
        <el-table-column prop="favorite_count" label="收藏数" width="80" align="center" sortable />
        <el-table-column prop="browse_count" label="浏览数" width="80" align="center" sortable />

        <el-table-column prop="create_time" label="注册时间" width="150" sortable>
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="320" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" size="small" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button v-if="!row.is_admin" type="warning" size="small" @click="handleSetAdmin(row)"
                :disabled="row.id === currentUserId">
                设管理员
              </el-button>
              <el-button
                :type="row.is_active ? 'danger' : 'success'"
                size="small"
                @click="handleToggleStatus(row)"
                :disabled="row.id === currentUserId"
              >
                {{ row.is_active ? '禁用' : '激活' }}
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

    <!-- 编辑用户对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑用户信息"
      width="500px"
      @close="handleEditDialogClose"
    >
      <el-form :model="editForm" :rules="editFormRules" ref="editFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="editForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="editForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="角色" prop="is_admin">
          <el-select v-model="editForm.is_admin" placeholder="请选择角色" style="width: 100%">
            <el-option label="普通用户" :value="false" />
            <el-option label="管理员" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-select v-model="editForm.is_active" placeholder="请选择状态" style="width: 100%">
            <el-option label="禁用" :value="false" />
            <el-option label="激活" :value="true" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveEdit" :loading="editLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import { Search, Edit } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
const currentUserId = computed(() => authStore.user?.id)

const loading = ref(false)
const users = ref([])

const filters = ref({
  search: '',
  is_admin: '',
  is_active: ''
})

const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

// 编辑对话框
const editDialogVisible = ref(false)
const editLoading = ref(false)
const editFormRef = ref(null)
const editForm = ref({
  id: null,
  username: '',
  email: '',
  is_admin: false,
  is_active: true
})

const editFormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

// 获取用户列表
const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.page_size,
      search: filters.value.search || undefined,
      is_admin: filters.value.is_admin || undefined,
      is_active: filters.value.is_active || undefined
    }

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

// 获取图片URL
const getImageUrl = (path) => {
  if (!path) return ''
  if (path.startsWith('http')) return path
  return import.meta.env.VITE_API_BASE_URL + path
}

// 分页处理
const handlePageChange = (val) => {
  pagination.value.page = val
  fetchUsers()
}

const handleSizeChange = (val) => {
  pagination.value.page_size = val
  fetchUsers()
}

// 编辑用户
const handleEdit = (row) => {
  editForm.value = {
    id: row.id,
    username: row.username,
    email: row.email || '',
    is_admin: row.is_admin,
    is_active: row.is_active
  }
  editDialogVisible.value = true
}

const handleEditDialogClose = () => {
  editFormRef.value?.resetFields()
  editForm.value = {
    id: null,
    username: '',
    email: '',
    is_admin: false,
    is_active: true
  }
}

const handleSaveEdit = async () => {
  const valid = await editFormRef.value?.validate().catch(() => false)
  if (!valid) return

  editLoading.value = true
  try {
    await adminApi.updateUser(editForm.value.id, {
      username: editForm.value.username,
      email: editForm.value.email,
      is_admin: editForm.value.is_admin,
      is_active: editForm.value.is_active
    })
    ElMessage.success('更新用户成功')
    editDialogVisible.value = false
    await fetchUsers()
  } catch (error) {
    console.error('Failed to update user:', error)
    ElMessage.error('更新用户失败')
  } finally {
    editLoading.value = false
  }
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

.table-card :deep(.el-table__header-wrapper) {
  background: var(--bg-dark);
}

.table-card :deep(.el-table__header) {
  background: var(--bg-dark);
}

.table-card :deep(.el-table__row) {
  background: transparent;
}

.table-card :deep(.el-table__row:hover) {
  background: var(--bg-light) !important;
}

.pagination-container {
  padding: var(--space-lg);
  display: flex;
  justify-content: flex-end;
  border-top: 1px solid var(--cinema-silver);
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-xs);
  justify-content: flex-start;
}

:deep(.el-form-item__label) {
  color: var(--text-light);
}

:deep(.el-input__inner),
:deep(.el-select .el-input__inner) {
  background: var(--bg-dark);
  border-color: var(--cinema-silver);
  color: var(--text-light);
}

:deep(.el-input__inner:focus),
:deep(.el-select .el-input__inner:focus) {
  border-color: var(--primary-color);
}

:deep(.el-tag) {
  border: none;
}

:deep(.el-dialog) {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

:deep(.el-dialog__title) {
  color: var(--text-gold);
  font-family: var(--font-display);
}

:deep(.el-dialog__body) {
  color: var(--text-light);
}
</style>
