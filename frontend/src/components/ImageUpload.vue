<template>
  <div>
    <el-dialog
      v-model="visible"
      :title="title"
    width="600px"
    @close="handleClose"
  >
    <div class="upload-container">
      <!-- 电影信息 -->
      <div class="movie-info" v-if="movie">
        <h3>{{ movie.title_cn || movie.title_en }}</h3>
        <p>电影ID: {{ movie.id }}</p>
      </div>

      <!-- 上传表单 -->
      <el-form label-width="100px">
        <!-- 海报上传 -->
        <el-form-item label="海报图">
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :data="{ movie_id: movie?.id, image_type: 'poster' }"
            :headers="uploadHeaders"
            :show-file-list="false"
            :on-success="handlePosterSuccess"
            :on-error="handleError"
            :before-upload="beforeUpload"
            accept="image/jpeg,image/png,image/webp"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                推荐: 600x900px (2:3), 最大10MB
              </div>
            </template>
          </el-upload>

          <!-- 海报预览 -->
          <div v-if="posterUrl" class="preview-container">
            <el-image
              :src="posterUrl"
              fit="contain"
              style="width: 150px; height: 225px"
              :preview-src-list="[posterUrl]"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
            <div class="preview-info">
              <el-tag size="small">当前海报</el-tag>
            </div>
          </div>
        </el-form-item>

        <!-- 轮播图上传 -->
        <el-form-item label="轮播图">
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :data="{ movie_id: movie?.id, image_type: 'banner' }"
            :headers="uploadHeaders"
            :show-file-list="false"
            :on-success="handleBannerSuccess"
            :on-error="handleError"
            :before-upload="beforeUpload"
            accept="image/jpeg,image/png,image/webp"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                推荐: 1920x800px (16:7), 最大10MB
              </div>
            </template>
          </el-upload>

          <!-- 轮播图预览 -->
          <div v-if="bannerUrl" class="preview-container">
            <el-image
              :src="bannerUrl"
              fit="contain"
              style="width: 320px; height: 133px"
              :preview-src-list="[bannerUrl]"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
            <div class="preview-info">
              <el-tag size="small">当前轮播图</el-tag>
            </div>
          </div>
        </el-form-item>
      </el-form>

      <!-- 批量上传 -->
      <el-divider>或使用批量上传</el-divider>
      <el-button @click="showBatchUpload = true" type="primary" plain>
        <el-icon><Upload /></el-icon>
        批量上传（海报+轮播图）
      </el-button>
    </div>

    <template #footer>
      <el-button @click="handleClose">关闭</el-button>
    </template>
  </el-dialog>

  <!-- 批量上传对话框 -->
  <el-dialog
    v-model="showBatchUpload"
    title="批量上传图片"
    width="500px"
    append-to-body
  >
    <el-upload
      class="batch-upload"
      :action="batchUploadUrl"
      :headers="uploadHeaders"
      :data="{ movie_id: movie?.id }"
      :multiple="false"
      :auto-upload="false"
      ref="batchUploadRef"
      :limit="2"
      accept="image/jpeg,image/png,image/webp"
      :on-change="handleBatchChange"
      :file-list="batchFileList"
    >
      <el-button type="primary">
        <el-icon><Upload /></el-icon>
        选择文件（可选择海报和轮播图）
      </el-button>
      <template #tip>
        <div class="el-upload__tip">
          可以同时选择海报和轮播图文件
        </div>
      </template>
    </el-upload>

    <template #footer>
      <el-button @click="showBatchUpload = false">取消</el-button>
      <el-button type="primary" @click="submitBatchUpload" :loading="uploading">
        开始上传
      </el-button>
    </template>
  </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled, Upload, Picture } from '@element-plus/icons-vue'
import { useAuthStore } from '@/store/auth'

const props = defineProps({
  movie: Object,
  modelValue: Boolean
})

const emit = defineEmits(['update:modelValue', 'success'])

const authStore = useAuthStore()
const showBatchUpload = ref(false)
const uploading = ref(false)
const batchUploadRef = ref()
const batchFileList = ref([])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const title = computed(() => {
  return props.movie ? `上传图片 - ${props.movie.title_cn || props.movie.title_en}` : '上传图片'
})

const posterUrl = computed(() => {
  return props.movie?.poster_image
})

const bannerUrl = computed(() => {
  return props.movie?.banner_image
})

const uploadUrl = computed(() => {
  return `${import.meta.env.VITE_API_BASE_URL || '/api'}/uploads/upload/${props.movie?.id}`
})

const batchUploadUrl = computed(() => {
  return `${import.meta.env.VITE_API_BASE_URL || '/api'}/uploads/batch-upload/${props.movie?.id}`
})

const uploadHeaders = computed(() => {
  const token = authStore.token
  return token ? { Authorization: `Bearer ${token}` } : {}
})

const beforeUpload = (rawFile) => {
  // 检查文件类型
  const isImage = rawFile.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }

  // 检查文件大小 (10MB)
  const isLt10M = rawFile.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return false
  }

  return true
}

const handlePosterSuccess = (response, _file, _fileList) => {
   handleSuccess('poster', response)
}

const handleBannerSuccess = (response, _file, _fileList) => {
   handleSuccess('banner', response)
}

const handleSuccess = (type, response) => {
  if (response.message === '图片上传成功') {
    ElMessage.success(`${type === 'poster' ? '海报' : '轮播图'}上传成功!`)
    emit('success')
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}


const handleError = (error) => {
  console.error('Upload error:', error)
  ElMessage.error('上传失败，请重试')
}

const handleClose = () => {
  visible.value = false
}

// 批量上传
const handleBatchChange = (_file, fileList) => {
  batchFileList.value = fileList
}

const submitBatchUpload = async () => {
  if (batchFileList.value.length === 0) {
    ElMessage.warning('请先选择文件')
    return
  }

  uploading.value = true

  try {
    const formData = new FormData()

    // 检查是否有海报和轮播图
    const posterFile = batchFileList.value.find((file) =>
      file.raw.type.includes('image') && file.raw.width < file.raw.height * 1.5
    )
    const bannerFile = batchFileList.value.find((file) =>
      file.raw.type.includes('image') && file.raw.width > file.raw.height * 1.5
    )

    if (posterFile) {
      formData.append('poster', posterFile.raw)
    }
    if (bannerFile) {
      formData.append('banner', bannerFile.raw)
    }

    // 使用 fetch 发送请求
    const token = authStore.token
    const response = await fetch(batchUploadUrl.value, {
      method: 'POST',
      headers: {
        'Authorization': token ? `Bearer ${token}` : ''
      },
      body: formData
    })

    const result = await response.json()

    if (response.ok) {
      ElMessage.success('批量上传成功!')
      showBatchUpload.value = false
      batchFileList.value = []
      emit('success')
    } else {
      ElMessage.error(result.detail || '上传失败')
    }
  } catch (error) {
    console.error('Batch upload error:', error)
    ElMessage.error('批量上传失败')
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
.upload-container {
  padding: var(--space-md) 0;
}

.movie-info {
  text-align: center;
  margin-bottom: var(--space-xl);
  padding-bottom: var(--space-lg);
  border-bottom: 1px solid var(--cinema-silver);
}

.movie-info h3 {
  font-family: var(--font-display);
  color: var(--text-gold);
  margin: 0 0 var(--space-xs) 0;
}

.movie-info p {
  color: var(--text-muted);
  margin: 0;
}

/* ==================== 上传组件样式 ==================== */
.upload-demo {
  width: 100%;
}

:deep(.el-upload-dragger) {
  background: var(--cinema-dark);
  border: 2px dashed var(--gold-dark);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  transition: all var(--transition-base);
}

:deep(.el-upload-dragger:hover) {
  border-color: var(--gold-primary);
  background: var(--cinema-charcoal);
}

:deep(.el-icon--upload) {
  font-size: 48px;
  color: var(--gold-muted);
  margin-bottom: var(--space-sm);
}

:deep(.el-upload__text) {
  color: var(--text-secondary);
}

:deep(.el-upload__text em) {
  color: var(--text-gold);
  font-style: normal;
}

:deep(.el-upload__tip) {
  color: var(--text-muted);
  font-size: var(--text-sm);
}

/* ==================== 预览样式 ==================== */
.preview-container {
  margin-top: var(--space-md);
  display: inline-flex;
  align-items: center;
  gap: var(--space-md);
  padding: var(--space-md);
  background: var(--cinema-dark);
  border-radius: var(--radius-md);
  border: 1px solid var(--gold-dark);
}

:deep(.el-image) {
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--cinema-charcoal);
}

.image-error {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  color: var(--text-muted);
}

.preview-info {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

/* ==================== 批量上传 ==================== */
.batch-upload {
  width: 100%;
}

:deep(.el-divider__text) {
  background: transparent;
  color: var(--text-secondary);
}
</style>
