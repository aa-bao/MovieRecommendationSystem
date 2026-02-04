<template>
  <div class="comment-form">
    <h3 class="section-title">发表评论</h3>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="0"
      @submit.prevent="handleSubmit"
    >
      <el-form-item prop="content">
        <el-input
          v-model="form.content"
          type="textarea"
          :rows="4"
          placeholder="参与讨论..."
          maxlength="500"
          show-word-limit
        />
      </el-form-item>

      <div class="form-footer">
        <el-button
          type="primary"
          :loading="loading"
          @click="handleSubmit"
        >
          发布评论
        </el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { commentsApi } from '@/api/comments'

const props = defineProps({
  movieId: {
    type: Number,
    required: true
  }
})

const emit = defineEmits(['success'])

const formRef = ref()
const loading = ref(false)

const form = reactive({
  content: ''
})

const rules = {
  content: [
    { required: true, message: '请输入评论内容', trigger: 'blur' },
    { min: 1, message: '评论内容不能为空', trigger: 'blur' }
  ]
}

const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()

    loading.value = true

    await commentsApi.createComment({
      movie_id: props.movieId,
      content: form.content
    })

    ElMessage.success('评论发布成功！')
    emit('success')

    // Reset form
    form.content = ''
    formRef.value.resetFields()
  } catch (error) {
    console.error('Failed to submit comment:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.comment-form {
  margin-top: var(--space-2xl);
  padding: var(--space-xl);
  background: var(--cinema-gray);
  border: 1px solid var(--gold-dark);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card), var(--shadow-glow);
}

.section-title {
  font-family: var(--font-display);
  font-size: var(--text-2xl);
  font-weight: 600;
  margin-bottom: var(--space-lg);
  color: var(--text-gold);
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.section-title::before {
  content: '✦';
  color: var(--gold-primary);
}

.form-footer {
  display: flex;
  justify-content: flex-end;
}

/* ==================== 表单样式 ==================== */
:deep(.el-form-item__label) {
  color: var(--text-primary);
  font-weight: 500;
}

:deep(.el-textarea__inner) {
  background: var(--cinema-dark) !important;
  border: 1px solid var(--cinema-silver) !important;
  color: var(--text-primary) !important;
  font-family: var(--font-body);
  line-height: 1.8;
  transition: all var(--transition-base) !important;
}

:deep(.el-textarea__inner:hover) {
  border-color: var(--gold-muted) !important;
}

:deep(.el-textarea__inner:focus) {
  border-color: var(--gold-primary) !important;
  box-shadow: var(--glow-gold) !important;
}

:deep(.el-textarea__inner::placeholder) {
  color: var(--text-muted) !important;
}

:deep(.el-input__count) {
  color: var(--text-muted) !important;
  background: transparent !important;
}

/* 提交按钮 */
:deep(.el-button--primary) {
  padding: var(--space-md) var(--space-2xl);
  font-size: var(--text-base);
  background: var(--gradient-gold) !important;
  border: none !important;
  font-weight: 600;
  letter-spacing: 1px;
  transition: all var(--transition-base) !important;
}

:deep(.el-button--primary:hover) {
  transform: translateY(-2px);
  box-shadow: var(--glow-gold-strong) !important;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .comment-form {
    padding: var(--space-lg);
  }

  .section-title {
    font-size: var(--text-xl);
  }
}
</style>
