<template>
  <div class="movies-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">电影管理</h1>
        <p class="page-subtitle">管理系统电影数据</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="showCreateDialog = true">
        添加电影
      </el-button>
    </div>

    <!-- 搜索 -->
    <el-card class="search-card">
      <el-form :inline="true" class="search-form">
        <el-form-item label="中文名">
          <el-input v-model="filters.title_cn" placeholder="搜索中文名" clearable @change="handleSearch" />
        </el-form-item>
        <el-form-item label="英文名">
          <el-input v-model="filters.title_en" placeholder="搜索英文名" clearable @change="handleSearch" />
        </el-form-item>
        <el-form-item label="导演">
          <el-input v-model="filters.director" placeholder="搜索导演" clearable @change="handleSearch" />
        </el-form-item>
        <el-form-item label="年份">
          <el-input-number v-model="filters.release_year" placeholder="年份" :min="1900" :max="2100" :controls="false" @change="handleSearch" class="year-input" />
        </el-form-item>
        <el-form-item label="评分">
          <el-input-number v-model="filters.avg_rating" placeholder="最低分" :min="0" :max="10" :precision="1" :step="0.5" :controls="false" @change="handleSearch" class="rating-input" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 电影列表 -->
    <el-card class="table-card">
      <el-table
        :data="movies"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />

        <el-table-column label="海报" width="100">
          <template #default="{ row }">
            <img
              v-if="row.poster_image || row.banner_image"
              :src="getImageUrl(row.poster_image || row.banner_image)"
              :alt="row.title_cn"
              @error="handleImageError"
              style="width: 60px; height: 90px; object-fit: cover; border-radius: 4px"
            />
            <div v-else class="image-placeholder">
              <el-icon><Picture /></el-icon>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="title_cn" label="中文标题" min-width="150" />
        <el-table-column prop="title_en" label="英文标题" min-width="150" />
        <el-table-column prop="director" label="导演" width="120" />
        <el-table-column prop="release_year" label="年份" width="80" />

        <el-table-column label="类型" width="150">
          <template #default="{ row }">
            <el-tag
              v-for="genre in row.genres?.slice(0, 2)"
              :key="genre"
              size="small"
              type="success"
              style="margin-right: 4px"
            >
              {{ genre }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="评分" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="warning">
              <div class="rating-tag-content">
                <el-icon><Star /></el-icon>
                <span>{{ row.rating?.average_rating?.toFixed(2) || '0.00' }}</span>
              </div>
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="watch_count" label="观看人数" width="100" align="center">
          <template #default="{ row }">
            <span>{{ row.watch_count || 0 }}</span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="180" fixed="right">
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
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchMovies"
          @current-change="fetchMovies"
        />
      </div>
    </el-card>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingMovie ? '编辑电影' : '添加电影'"
      width="700px"
      @close="handleDialogClose"
    >
      <el-form :model="movieForm" label-width="100px">
        <el-form-item label="中文标题" required>
          <el-input v-model="movieForm.title_cn" placeholder="请输入中文标题" />
        </el-form-item>

        <el-form-item label="英文标题">
          <el-input v-model="movieForm.title_en" placeholder="请输入英文标题" />
        </el-form-item>

        <el-form-item label="导演">
          <el-input v-model="movieForm.director" placeholder="请输入导演" />
        </el-form-item>

        <el-form-item label="演员">
          <el-input v-model="movieForm.actors" placeholder="请输入主演，用逗号分隔" />
        </el-form-item>

        <el-form-item label="上映年份">
          <el-input-number v-model="movieForm.release_year" :min="1900" :max="2100" />
        </el-form-item>

        <el-form-item label="类型">
          <el-select
            v-model="movieForm.genres"
            multiple
            placeholder="选择类型"
            style="width: 100%"
          >
            <el-option label="动作" value="动作" />
            <el-option label="喜剧" value="喜剧" />
            <el-option label="剧情" value="剧情" />
            <el-option label="科幻" value="科幻" />
            <el-option label="爱情" value="爱情" />
            <el-option label="悬疑" value="悬疑" />
            <el-option label="动画" value="动画" />
            <el-option label="犯罪" value="犯罪" />
            <el-option label="冒险" value="冒险" />
            <el-option label="战争" value="战争" />
          </el-select>
        </el-form-item>

        <el-form-item label="简介">
          <el-input
            v-model="movieForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入电影简介"
          />
        </el-form-item>

        <!-- 海报上传 -->
        <el-form-item label="海报">
          <div class="upload-container">
            <el-upload
              :action="posterUploadAction"
              :headers="uploadHeaders"
              :show-file-list="false"
              :before-upload="beforePosterUpload"
              :on-success="handlePosterSuccess"
              :on-error="handleUploadError"
              accept=".jpg,.jpeg,.png,.webp"
              :disabled="editingMovie === null && tempMovieId === null"
            >
              <div class="upload-area" v-if="!movieForm.poster_image">
                <el-icon class="upload-icon"><Plus /></el-icon>
                <div class="upload-text">点击上传海报</div>
                <div class="upload-hint">支持 jpg、png、webp 格式，最大10MB</div>
              </div>
              <div class="image-preview" v-else>
                <el-image
                  :src="getImageUrl(movieForm.poster_image)"
                  fit="cover"
                  style="width: 120px; height: 180px; border-radius: 4px"
                >
                  <template #error>
                    <div class="image-error">加载失败</div>
                  </template>
                </el-image>
                <div class="image-mask">
                  <el-icon @click.stop="removePoster" class="delete-icon"><Delete /></el-icon>
                </div>
              </div>
            </el-upload>
          </div>
        </el-form-item>

        <!-- 轮播图上传 -->
        <el-form-item label="轮播图">
          <div class="upload-container">
            <el-upload
              :action="bannerUploadAction"
              :headers="uploadHeaders"
              :show-file-list="false"
              :before-upload="beforeBannerUpload"
              :on-success="handleBannerSuccess"
              :on-error="handleUploadError"
              accept=".jpg,.jpeg,.png,.webp"
              :disabled="editingMovie === null && tempMovieId === null"
            >
              <div class="upload-area" v-if="!movieForm.banner_image">
                <el-icon class="upload-icon"><Plus /></el-icon>
                <div class="upload-text">点击上传轮播图</div>
                <div class="upload-hint">支持 jpg、png、webp 格式，最大10MB</div>
              </div>
              <div class="image-preview banner-preview" v-else>
                <el-image
                  :src="getImageUrl(movieForm.banner_image)"
                  fit="cover"
                  style="width: 240px; height: 100px; border-radius: 4px"
                >
                  <template #error>
                    <div class="image-error">加载失败</div>
                  </template>
                </el-image>
                <div class="image-mask">
                  <el-icon @click.stop="removeBanner" class="delete-icon"><Delete /></el-icon>
                </div>
              </div>
            </el-upload>
          </div>
        </el-form-item>

        <!-- 视频URL -->
        <el-form-item label="视频播放链接">
          <div class="video-urls-container">
            <div v-for="(video, index) in movieForm.video_urls" :key="index" class="video-url-item">
              <el-select
                v-model="movieForm.video_urls[index].platform"
                placeholder="选择平台"
                class="platform-select"
              >
                <el-option label="腾讯视频" value="tencent" />
                <el-option label="爱奇艺" value="iqiyi" />
                <el-option label="芒果TV" value="mangotv" />
                <el-option label="优酷视频" value="youku" />
              </el-select>
              <el-input
                v-model="movieForm.video_urls[index].url"
                placeholder="请输入视频URL"
                class="url-input"
              />
              <el-button
                type="danger"
                size="small"
                @click="removeVideoUrl(index)"
                class="remove-btn"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button
              type="primary"
              size="small"
              @click="addVideoUrl"
              class="add-btn"
            >
              <el-icon><Plus /></el-icon>
              添加视频链接
            </el-button>
          </div>
        </el-form-item>

        <!-- 提示信息 -->
        <el-alert
          v-if="!editingMovie && !tempMovieId"
          title="请先填写电影信息并保存后，再上传图片"
          type="info"
          :closable="false"
          show-icon
        />
      </el-form>

      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ editingMovie || tempMovieId ? '保存' : '下一步（上传图片）' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { Plus, Search, Picture, Star, Delete } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
const loading = ref(false)
const movies = ref([])
const filters = ref({
  title_cn: '',
  title_en: '',
  director: '',
  release_year: null,
  avg_rating: null
})
const showCreateDialog = ref(false)
const editingMovie = ref(null)
const submitting = ref(false)
const tempMovieId = ref(null) // 用于新创建电影的临时ID

const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

const movieForm = ref({
  title_cn: '',
  title_en: '',
  director: '',
  actors: '',
  description: '',
  release_year: new Date().getFullYear(),
  genres: [],
  poster_image: '',
  banner_image: '',
  video_urls: []
})

// 上传配置
const posterUploadAction = computed(() => {
  const movieId = editingMovie.value?.id ?? tempMovieId.value
  if (movieId === null || movieId === undefined) return ''
  return `http://localhost:8000/api/uploads/upload/${movieId}?image_type=poster`
})

const bannerUploadAction = computed(() => {
  const movieId = editingMovie.value?.id ?? tempMovieId.value
  if (movieId === null || movieId === undefined) return ''
  return `http://localhost:8000/api/uploads/upload/${movieId}?image_type=banner`
})

const uploadHeaders = computed(() => ({
  'Authorization': `Bearer ${authStore.token}`
}))

// 获取完整图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  const fullUrl = `http://localhost:8000${url}`
  return fullUrl
}

// 图片加载错误处理
const handleImageError = (event) => {
  console.error('Image failed to load:', event.target.src)
}

// 获取电影列表
const fetchMovies = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.page_size
    }

    if (filters.value.title_cn) params.title_cn = filters.value.title_cn
    if (filters.value.title_en) params.title_en = filters.value.title_en
    if (filters.value.director) params.director = filters.value.director
    if (filters.value.release_year) params.release_year = filters.value.release_year
    if (filters.value.avg_rating) params.avg_rating = filters.value.avg_rating

    const response = await adminApi.getMoviesAdmin(params)
    movies.value = response.data.items
    pagination.value.total = response.data.total
  } catch (error) {
    console.error('Failed to fetch movies:', error)
    ElMessage.error('获取电影列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索处理
const handleSearch = () => {
  pagination.value.page = 1
  fetchMovies()
}

// 重置筛选
const resetFilters = () => {
  filters.value = {
    title_cn: '',
    title_en: '',
    director: '',
    release_year: null,
    avg_rating: null
  }
  handleSearch()
}

// 编辑电影
const handleEdit = (movie) => {
  editingMovie.value = movie
  tempMovieId.value = null
  movieForm.value = {
    title_cn: movie.title_cn,
    title_en: movie.title_en || '',
    director: movie.director || '',
    actors: movie.actors || '',
    description: movie.description || '',
    release_year: movie.release_year || new Date().getFullYear(),
    genres: movie.genres || [],
    poster_image: movie.poster_image || '',
    banner_image: movie.banner_image || '',
    video_urls: movie.video_urls || []
  }
  // 确保平台名称正确
  movieForm.value.video_urls.forEach(video => {
    if (video.platform && !video.name) {
      if (video.platform === 'tencent') {
        video.name = '腾讯视频'
      } else if (video.platform === 'iqiyi') {
        video.name = '爱奇艺'
      } else if (video.platform === 'mangotv') {
        video.name = '芒果TV'
      }
    }
  })
  showCreateDialog.value = true
}

// 删除电影
const handleDelete = async (movie) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除电影 "${movie.title_cn}" 吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error'
      }
    )

    await adminApi.deleteMovie(movie.id)
    ElMessage.success('删除成功')
    fetchMovies()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete movie:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 上传前验证
const beforePosterUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return false
  }

  // 修改上传URL的image_type参数
  const movieId = editingMovie.value?.id || tempMovieId.value
  if (!movieId) {
    ElMessage.warning('请先保存电影信息')
    return false
  }

  return true
}

const beforeBannerUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return false
  }

  const movieId = editingMovie.value?.id || tempMovieId.value
  if (!movieId) {
    ElMessage.warning('请先保存电影信息')
    return false
  }

  return true
}

// 上传成功回调
const handlePosterSuccess = (response) => {
  if (response.url) {
    movieForm.value.poster_image = response.url
    ElMessage.success('海报上传成功')
  }
}

const handleBannerSuccess = (response) => {
  if (response.url) {
    movieForm.value.banner_image = response.url
    ElMessage.success('轮播图上传成功')
  }
}

// 上传失败回调
const handleUploadError = (error) => {
  console.error('Upload error:', error)
  ElMessage.error('图片上传失败')
}

// 移除海报
const removePoster = () => {
  movieForm.value.poster_image = ''
}

// 移除轮播图
const removeBanner = () => {
  movieForm.value.banner_image = ''
}

// 添加视频URL
const addVideoUrl = () => {
  movieForm.value.video_urls.push({
    platform: '',
    name: '',
    url: ''
  })
}

// 移除视频URL
const removeVideoUrl = (index) => {
  movieForm.value.video_urls.splice(index, 1)
}

// 提交表单
const handleSubmit = async () => {
  if (!movieForm.value.title_cn) {
    ElMessage.warning('请输入中文标题')
    return
  }

  // 清理无效的视频URL（空平台或空URL）
  const validVideoUrls = movieForm.value.video_urls.filter(video =>
    video.platform && video.url
  )

  // 为每个视频URL设置正确的名称
  const processedVideoUrls = validVideoUrls.map(video => {
    let name = video.name
    if (!name) {
      if (video.platform === 'tencent') name = '腾讯视频'
      else if (video.platform === 'iqiyi') name = '爱奇艺'
      else if (video.platform === 'mangotv') name = '芒果TV'
      else if (video.platform === 'youku') name = '优酷视频'
    }
    return {
      platform: video.platform,
      name: name,
      url: video.url
    }
  })

  submitting.value = true
  try {
    if (editingMovie.value) {
      // 更新现有电影
      const data = {
        ...movieForm.value,
        poster_image: movieForm.value.poster_image || undefined,
        banner_image: movieForm.value.banner_image || undefined,
        video_urls: processedVideoUrls
      }
      await adminApi.updateMovie(editingMovie.value.id, data)
      ElMessage.success('更新成功')
      showCreateDialog.value = false
    } else if (tempMovieId.value) {
      // 已创建电影，只更新
      const data = {
        ...movieForm.value,
        poster_image: movieForm.value.poster_image || undefined,
        banner_image: movieForm.value.banner_image || undefined,
        video_urls: processedVideoUrls
      }
      await adminApi.updateMovie(tempMovieId.value, data)
      ElMessage.success('保存成功')
      showCreateDialog.value = false
    } else {
      // 创建新电影（先不包含图片）
      const data = {
        title_cn: movieForm.value.title_cn,
        title_en: movieForm.value.title_en,
        director: movieForm.value.director,
        actors: movieForm.value.actors,
        description: movieForm.value.description,
        release_year: movieForm.value.release_year,
        genres: movieForm.value.genres,
        video_urls: processedVideoUrls
      }

      const response = await adminApi.createMovie(data)
      tempMovieId.value = response.data.id
      ElMessage.success('电影创建成功，现在可以上传图片了')

      // 不关闭对话框，让用户继续上传图片
    }

    if (!tempMovieId.value || editingMovie.value) {
      editingMovie.value = null
      tempMovieId.value = null
      fetchMovies()
    }
  } catch (error) {
    console.error('Failed to save movie:', error)
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

// 监听对话框关闭，重置表单
const handleDialogClose = () => {
  editingMovie.value = null
  tempMovieId.value = null
  movieForm.value = {
    title_cn: '',
    title_en: '',
    director: '',
    actors: '',
    description: '',
    release_year: new Date().getFullYear(),
    genres: [],
    poster_image: '',
    banner_image: '',
    video_urls: []
  }
}

onMounted(() => {
  fetchMovies()
})
</script>

<style scoped>
.movies-view {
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

.year-input, .rating-input {
  width: 120px;
}

.table-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
}

.table-card :deep(.el-card__body) {
  padding: 0;
}

.image-placeholder {
  width: 60px;
  height: 90px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--cinema-charcoal);
  border-radius: 4px;
  color: var(--text-muted);
}

.pagination-container {
  padding: var(--space-lg);
  display: flex;
  justify-content: flex-end;
}

/* 上传组件样式 */
.upload-container {
  width: 100%;
}

.upload-area {
  width: 200px;
  height: 120px;
  border: 2px dashed var(--cinema-silver);
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  background: var(--cinema-charcoal);
}

.upload-area:hover {
  border-color: var(--accent-gold);
  background: var(--cinema-gray);
}

.upload-icon {
  font-size: 32px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.upload-text {
  color: var(--text-primary);
  font-size: 14px;
  margin-bottom: 4px;
}

.upload-hint {
  color: var(--text-muted);
  font-size: 12px;
  text-align: center;
  padding: 0 12px;
}

.image-preview {
  position: relative;
  display: inline-block;
}

.image-preview.banner-preview {
  width: 240px;
  height: 100px;
}

.image-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: none;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.image-preview:hover .image-mask {
  display: flex;
}

.delete-icon {
  font-size: 24px;
  color: #f56c6c;
  cursor: pointer;
}

.image-error {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--cinema-charcoal);
  color: var(--text-muted);
  font-size: 12px;
}

/* 视频URL样式 */
.video-urls-container {
  width: 100%;
}

.video-url-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  gap: 10px;
}

.platform-select {
  width: 120px;
}

.url-input {
  flex: 1;
  min-width: 300px;
}

.remove-btn {
  flex-shrink: 0;
}

.add-btn {
  margin-top: 10px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .video-url-item {
    flex-direction: column;
    align-items: stretch;
    gap: 5px;
  }

  .platform-select {
    width: 100%;
  }

  .url-input {
    min-width: auto;
  }

  .remove-btn {
    align-self: flex-end;
  }
}

:deep(.el-upload) {
  width: 100%;
  display: block;
}

:deep(.el-upload .upload-area),
:deep(.el-upload .image-preview) {
  width: fit-content;
}

.rating-tag-content {
  display: flex;
  align-items: center;
  gap: 4px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}
</style>
