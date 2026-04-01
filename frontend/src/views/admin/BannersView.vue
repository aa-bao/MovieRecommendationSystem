<template>
  <div class="banners-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">轮播图管理</h1>
        <p class="page-subtitle">管理首页轮播图展示</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="handleAdd">
        添加轮播图
      </el-button>
    </div>

    <!-- 筛选 -->
    <el-card class="search-card">
      <el-form :inline="true" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="filterStatus" placeholder="全部" clearable @change="fetchBanners">
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchBanners">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 轮播图列表 -->
    <el-card class="table-card">
      <el-table :data="banners" v-loading="loading" stripe style="width: 100%">
        <el-table-column type="index" label="序号" width="80" />

        <el-table-column label="轮播图预览" width="200">
          <template #default="{ row }">
            <img
              :src="getImageUrl(row.banner_image)"
              :alt="row.title_cn"
              @error="handleImageError"
              class="banner-preview"
            />
          </template>
        </el-table-column>

        <el-table-column label="电影信息" min-width="200">
          <template #default="{ row }">
            <div class="movie-info">
              <h4>{{ row.title_cn || row.title_en }}</h4>
              <p class="movie-meta">
                {{ row.release_year }} · {{ row.director }}
              </p>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="排序" width="130" align="center">
          <template #default="{ row }">
            <el-input-number
              class="sort-input"
              v-model="row.banner_order"
              :min="0"
              :max="100"
              :controls="false"
              size="small"
              @change="handleSortChange(row)"
            />
          </template>
        </el-table-column>

        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_active"
              @change="handleStatusChange(row)"
            />
          </template>
        </el-table-column>

        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" size="small" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button type="danger" size="small" @click="handleDelete(row)">
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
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

    <!-- 添加/编辑轮播图对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingBanner ? '编辑轮播图' : '添加轮播图'"
      width="600px"
      @close="handleDialogClose"
    >
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="选择电影" prop="movie_id">
          <el-select
            v-model="form.movie_id"
            placeholder="搜索并选择电影"
            filterable
            remote
            :remote-method="searchMovies"
            :loading="movieSearchLoading"
            style="width: 100%"
          >
            <el-option
              v-for="movie in movieOptions"
              :key="movie.id"
              :label="movie.title_cn || movie.title_en"
              :value="movie.id"
            >
              <div class="movie-option">
                <img
                  :src="getImageUrl(movie.poster_image)"
                  class="movie-option-poster"
                  @error="$event.target.style.display='none'"
                />
                <div class="movie-option-info">
                  <span class="movie-option-title">{{ movie.title_cn || movie.title_en }}</span>
                  <span class="movie-option-meta">{{ movie.release_year }} · {{ movie.director }}</span>
                </div>
              </div>
            </el-option>
          </el-select>
        </el-form-item>

        <el-form-item label="排序">
          <el-input-number v-model="form.banner_order" :min="0" :max="100" />
          <span class="form-tip">数字越小越靠前</span>
        </el-form-item>

        <el-form-item label="状态">
          <el-switch
            v-model="form.is_active"
            active-text="启用"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ editingBanner ? '保存' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api/index'
import { useImageUrl } from '@/composables/useImageUrl'

const { getImageUrl } = useImageUrl()

// 数据
const banners = ref([])
const loading = ref(false)
const submitting = ref(false)
const filterStatus = ref('')

// 分页
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// 对话框
const dialogVisible = ref(false)
const editingBanner = ref(null)
const formRef = ref(null)
const form = reactive({
  movie_id: null,
  banner_order: 0,
  is_active: true
})

const formRules = {
  movie_id: [{ required: true, message: '请选择电影', trigger: 'change' }]
}

// 电影搜索
const movieOptions = ref([])
const movieSearchLoading = ref(false)

const searchMovies = async (query) => {
  if (!query || query.trim().length === 0) return
  movieSearchLoading.value = true
  try {
    const response = await api.get('/movies/', { params: { search: query, page_size: 10 } })
    movieOptions.value = response.data?.items || []
  } catch (error) {
    console.error('搜索电影失败:', error)
  } finally {
    movieSearchLoading.value = false
  }
}

// 获取轮播图列表
const fetchBanners = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size
    }
    if (filterStatus.value !== '') {
      params.is_active = filterStatus.value
    }
    const response = await api.get('/banners/', { params })
    banners.value = response.data?.items || []
    pagination.total = response.data?.total || 0
  } catch (error) {
    console.error('获取轮播图列表失败:', error)
    ElMessage.error('获取轮播图列表失败')
  } finally {
    loading.value = false
  }
}

// 分页处理
const handlePageChange = (page) => {
  pagination.page = page
  fetchBanners()
}

const handleSizeChange = (size) => {
  pagination.page_size = size
  pagination.page = 1
  fetchBanners()
}

// 重置筛选
const resetFilter = () => {
  filterStatus.value = ''
  pagination.page = 1
  fetchBanners()
}

// 添加轮播图
const handleAdd = () => {
  editingBanner.value = null
  form.movie_id = null
  form.banner_order = 0
  form.is_active = true
  movieOptions.value = []
  dialogVisible.value = true
}

// 编辑轮播图
const handleEdit = (row) => {
  editingBanner.value = row
  form.movie_id = row.movie_id
  form.banner_order = row.banner_order
  form.is_active = row.is_active
  // 设置电影选项
  movieOptions.value = [{
    id: row.movie_id,
    title_cn: row.title_cn,
    title_en: row.title_en,
    poster_image: row.poster_image,
    release_year: row.release_year,
    director: row.director
  }]
  dialogVisible.value = true
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    const data = {
      movie_id: form.movie_id,
      banner_order: form.banner_order,
      is_active: form.is_active
    }

    if (editingBanner.value) {
      await api.put(`/banners/${editingBanner.value.id}`, data)
      ElMessage.success('轮播图更新成功')
    } else {
      await api.post('/banners/', data)
      ElMessage.success('轮播图创建成功')
    }
    dialogVisible.value = false
    fetchBanners()
  } catch (error) {
    console.error('保存轮播图失败:', error)
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    submitting.value = false
  }
}

// 关闭对话框
const handleDialogClose = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
}

// 删除轮播图
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除轮播图 "${row.title_cn || row.title_en}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await api.delete(`/banners/${row.id}`)
    ElMessage.success('删除成功')
    fetchBanners()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除轮播图失败:', error)
      const errorMsg = error.response?.data?.detail || error.response?.data?.message || '删除失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 状态切换
const handleStatusChange = async (row) => {
  try {
    await api.put(`/banners/${row.id}`, {
      is_active: row.is_active
    })
    ElMessage.success(row.is_active ? '已启用' : '已禁用')
  } catch (error) {
    console.error('更新状态失败:', error)
    ElMessage.error('更新状态失败')
    row.is_active = !row.is_active
  }
}

// 排序变更
const handleSortChange = async (row) => {
  try {
    await api.put(`/banners/${row.id}`, {
      banner_order: row.banner_order
    })
    ElMessage.success('排序更新成功')
    fetchBanners()
  } catch (error) {
    console.error('更新排序失败:', error)
    ElMessage.error('更新排序失败')
  }
}

// 图片处理
const handleImageError = (event) => {
  event.target.src = '/default-banner.jpg'
}

onMounted(() => {
  fetchBanners()
})
</script>

<style scoped>
.banners-view {
  max-width: 1600px;
  margin: 0 auto;
  padding-top: 80px;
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

.search-form {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.search-form .el-form-item {
  margin-right: 0;
  margin-bottom: 10px;
}

.table-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

.table-card :deep(.el-card__body) {
  padding: 0;
}

.banner-preview {
  width: 160px;
  height: 90px;
  object-fit: cover;
  border-radius: 4px;
  background: var(--cinema-charcoal);
}

.movie-info h4 {
  margin: 0 0 8px 0;
  font-size: var(--text-base);
  color: var(--text-primary);
}

.movie-meta {
  font-size: var(--text-sm);
  color: var(--text-muted);
}

.sort-input {
  width: 100%;
}

.table-card :deep(.sort-input .el-input__wrapper) {
  width: 100%;
}

.pagination-container {
  padding: var(--space-lg);
  display: flex;
  justify-content: flex-end;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.form-tip {
  margin-left: 8px;
  color: var(--text-muted);
  font-size: var(--text-sm);
}

/* 电影选择器样式 */
.movie-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 0;
}

.movie-option-poster {
  width: 40px;
  height: 60px;
  object-fit: cover;
  border-radius: 4px;
  background: var(--cinema-charcoal);
}

.movie-option-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.movie-option-title {
  font-weight: 500;
  color: var(--text-primary);
}

.movie-option-meta {
  font-size: var(--text-sm);
  color: var(--text-muted);
}
</style>
