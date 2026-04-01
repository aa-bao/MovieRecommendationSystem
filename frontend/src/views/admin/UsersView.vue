<template>
  <div class="users-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">用户管理</h1>
        <p class="page-subtitle">管理系统用户和权限</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="openCreateDialog">新增用户</el-button>
    </div>

    <el-card class="search-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="搜索用户">
          <el-input v-model="filters.search" placeholder="输入用户名搜索" clearable @change="fetchUsers">
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="用户类型">
          <el-select v-model="filters.is_admin" placeholder="全部" clearable @change="fetchUsers" style="width: 120px">
            <el-option label="管理员" :value="true" />
            <el-option label="普通用户" :value="false" />
          </el-select>
        </el-form-item>

        <el-form-item label="状态">
          <el-select v-model="filters.is_active" placeholder="全部" clearable @change="fetchUsers" style="width: 120px">
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table :data="users" v-loading="loading" stripe style="width: 100%" size="small">
        <el-table-column prop="id" label="ID" width="70" sortable />

        <el-table-column label="头像" width="74" align="center">
          <template #default="{ row }">
            <el-avatar :size="36" :src="getImageUrl(row.avatar)">
              {{ row.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
          </template>
        </el-table-column>

        <el-table-column prop="username" label="用户名" min-width="120" show-overflow-tooltip />

        <el-table-column label="角色" width="96" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_admin" type="warning" effect="dark" size="small">管理员</el-tag>
            <el-tag v-else type="info" size="small">普通用户</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="82" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '激活' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="ratings_count" label="评分数" width="90" align="center" sortable />
        <el-table-column prop="watch_count" label="想看数" width="90" align="center" sortable />
        <el-table-column prop="favorite_count" label="收藏数" width="90" align="center" sortable />
        <el-table-column prop="browse_count" label="浏览数" width="90" align="center" sortable />

        <el-table-column prop="create_time" label="注册时间" width="170" sortable>
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="340" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" size="small" @click="openEditDialog(row)" :disabled="row.id === currentUserId">
                编辑
              </el-button>
              <el-button
                v-if="!row.is_admin"
                type="warning"
                size="small"
                @click="handleSetAdmin(row)"
                :disabled="row.id === currentUserId"
              >
                设为管理员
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

      <div class="pagination-container">
        <el-pagination
          :current-page="pagination.page"
          @update:current-page="handlePageChange"
          :page-size="pagination.page_size"
          @update:page-size="handleSizeChange"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
        />
      </div>
    </el-card>

    <el-dialog v-model="createDialogVisible" title="新增用户" width="520px" @close="resetCreateDialog">
      <el-form ref="createFormRef" :model="createForm" :rules="createFormRules" label-width="86px">
        <el-form-item label="头像">
          <div class="avatar-editor">
            <el-avatar :size="64" :src="createAvatarPreview || ''">
              {{ createForm.username?.charAt(0)?.toUpperCase() || 'U' }}
            </el-avatar>
            <el-upload
              :auto-upload="false"
              :show-file-list="false"
              :before-upload="beforeAvatarUpload"
              :on-change="handleCreateAvatarSelect"
            >
              <el-button :icon="Upload">选择头像</el-button>
            </el-upload>
          </div>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="createForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="createForm.password" type="password" show-password placeholder="请输入密码（至少 6 位）" />
        </el-form-item>
        <el-form-item label="角色" prop="is_admin">
          <el-select v-model="createForm.is_admin" style="width: 100%">
            <el-option label="普通用户" :value="false" />
            <el-option label="管理员" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-select v-model="createForm.is_active" style="width: 100%">
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="createLoading" @click="handleCreateUser">创建</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="editDialogVisible" title="编辑用户" width="560px" @close="resetEditDialog">
      <el-form ref="editFormRef" :model="editForm" :rules="editFormRules" label-width="86px">
        <el-form-item label="头像">
          <div class="avatar-editor">
            <el-avatar :size="64" :src="getImageUrl(editForm.avatar)">
              {{ editForm.username?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <el-upload
              :show-file-list="false"
              :before-upload="beforeAvatarUpload"
              :http-request="handleAvatarUpload"
              :disabled="avatarUploading || !editForm.id"
            >
              <el-button :icon="Upload" :loading="avatarUploading">上传头像</el-button>
            </el-upload>
          </div>
        </el-form-item>

        <el-form-item label="用户名" prop="username">
          <el-input v-model="editForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="角色" prop="is_admin">
          <el-select v-model="editForm.is_admin" style="width: 100%">
            <el-option label="普通用户" :value="false" />
            <el-option label="管理员" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-select v-model="editForm.is_active" style="width: 100%">
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleSaveEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { Plus, Search, Upload } from '@element-plus/icons-vue'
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

const createDialogVisible = ref(false)
const createLoading = ref(false)
const createAvatarFile = ref(null)
const createAvatarPreview = ref('')
const createFormRef = ref(null)
const createForm = ref({
  username: '',
  password: '',
  is_admin: false,
  is_active: true
})

const createFormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度需在 3-50 之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 100, message: '密码长度需在 6-100 之间', trigger: 'blur' }
  ]
}

const editDialogVisible = ref(false)
const editLoading = ref(false)
const avatarUploading = ref(false)
const editFormRef = ref(null)
const editForm = ref({
  id: null,
  username: '',
  avatar: '',
  is_admin: false,
  is_active: true
})

const editFormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度需在 3-50 之间', trigger: 'blur' }
  ]
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const response = await adminApi.getUsers({
      page: pagination.value.page,
      page_size: pagination.value.page_size,
      search: filters.value.search || undefined,
      is_admin: filters.value.is_admin,
      is_active: filters.value.is_active
    })
    users.value = response.data.items || []
    pagination.value.total = response.data.total || 0
  } catch (error) {
    console.error('Failed to fetch users:', error)
  } finally {
    loading.value = false
  }
}

const openCreateDialog = () => {
  createDialogVisible.value = true
}

const resetCreateDialog = () => {
  createFormRef.value?.resetFields()
  if (createAvatarPreview.value?.startsWith('blob:')) {
    URL.revokeObjectURL(createAvatarPreview.value)
  }
  createAvatarFile.value = null
  createAvatarPreview.value = ''
  createForm.value = {
    username: '',
    password: '',
    is_admin: false,
    is_active: true
  }
}

const handleCreateUser = async () => {
  const valid = await createFormRef.value?.validate().catch(() => false)
  if (!valid) return

  createLoading.value = true
  try {
    const createResp = await adminApi.createUser({
      username: createForm.value.username,
      password: createForm.value.password,
      is_admin: createForm.value.is_admin,
      is_active: createForm.value.is_active
    })
    const newUserId = createResp.data?.user?.id
    if (newUserId && createAvatarFile.value) {
      await adminApi.uploadUserAvatar(newUserId, createAvatarFile.value)
    }
    ElMessage.success('新增用户成功')
    createDialogVisible.value = false
    await fetchUsers()
  } catch (error) {
    console.error('Failed to create user:', error)
  } finally {
    createLoading.value = false
  }
}

const openEditDialog = (row) => {
  editForm.value = {
    id: row.id,
    username: row.username,
    avatar: row.avatar || '',
    is_admin: row.is_admin,
    is_active: row.is_active
  }
  editDialogVisible.value = true
}

const resetEditDialog = () => {
  editFormRef.value?.resetFields()
  editForm.value = {
    id: null,
    username: '',
    avatar: '',
    is_admin: false,
    is_active: true
  }
}

const beforeAvatarUpload = (rawFile) => {
  const isImage = ['image/jpeg', 'image/png', 'image/webp'].includes(rawFile.type)
  const isLt2M = rawFile.size / 1024 / 1024 < 2
  if (!isImage) ElMessage.error('仅支持 JPG/PNG/WebP')
  if (!isLt2M) ElMessage.error('头像不能超过 2MB')
  return isImage && isLt2M
}

const handleCreateAvatarSelect = (file) => {
  if (createAvatarPreview.value?.startsWith('blob:')) {
    URL.revokeObjectURL(createAvatarPreview.value)
  }
  createAvatarFile.value = file.raw || null
  createAvatarPreview.value = file.raw ? URL.createObjectURL(file.raw) : ''
}

const handleAvatarUpload = async (options) => {
  if (!editForm.value.id) {
    ElMessage.error('请先选择用户')
    return
  }
  avatarUploading.value = true
  try {
    const response = await adminApi.uploadUserAvatar(editForm.value.id, options.file)
    editForm.value.avatar = response.data?.url || ''
    ElMessage.success('头像上传成功')
    options.onSuccess?.(response)
  } catch (error) {
    console.error('Failed to upload avatar:', error)
    options.onError?.(error)
  } finally {
    avatarUploading.value = false
  }
}

const handleSaveEdit = async () => {
  const valid = await editFormRef.value?.validate().catch(() => false)
  if (!valid) return

  editLoading.value = true
  try {
    await adminApi.updateUser(editForm.value.id, {
      username: editForm.value.username,
      avatar: editForm.value.avatar,
      is_admin: editForm.value.is_admin,
      is_active: editForm.value.is_active
    })
    ElMessage.success('更新用户成功')
    editDialogVisible.value = false
    await fetchUsers()
  } catch (error) {
    console.error('Failed to update user:', error)
  } finally {
    editLoading.value = false
  }
}

const handleSetAdmin = async (user) => {
  try {
    await ElMessageBox.confirm(`确定将用户“${user.username}”设为管理员吗？`, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.updateUser(user.id, { is_admin: true })
    ElMessage.success('设置成功')
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') console.error('Failed to set admin:', error)
  }
}

const handleToggleStatus = async (user) => {
  const action = user.is_active ? '禁用' : '激活'
  try {
    await ElMessageBox.confirm(`确定要${action}用户“${user.username}”吗？`, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await adminApi.updateUser(user.id, { is_active: !user.is_active })
    ElMessage.success(`${action}成功`)
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') console.error('Failed to update status:', error)
  }
}

const handleDelete = async (user) => {
  try {
    await ElMessageBox.confirm(`确定删除用户“${user.username}”吗？此操作不可恢复。`, '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    await adminApi.deleteUser(user.id)
    ElMessage.success('删除成功')
    await fetchUsers()
  } catch (error) {
    if (error !== 'cancel') console.error('Failed to delete user:', error)
  }
}

const handlePageChange = (page) => {
  pagination.value.page = page
  fetchUsers()
}

const handleSizeChange = (size) => {
  pagination.value.page_size = size
  pagination.value.page = 1
  fetchUsers()
}

const getImageUrl = (path) => {
  if (!path) return ''
  if (path.startsWith('http')) return path
  if (path.startsWith('/uploads/')) return path
  return path.startsWith('/') ? path : `/${path}`
}

const formatDate = (dateStr) => {
  if (!dateStr) return '--'
  const date = new Date(dateStr)
  return Number.isNaN(date.getTime()) ? '--' : date.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.users-view {
  max-width: 100%;
}

.avatar-editor {
  display: flex;
  align-items: center;
  gap: 12px;
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
</style>
