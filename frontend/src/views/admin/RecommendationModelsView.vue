<template>
  <div class="recommendation-models-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">推荐模型管理</h1>
        <p class="page-subtitle">手动调参、切换模型、重建推荐与执行推理</p>
      </div>
      <div class="header-actions">
        <el-tag :type="taskStatusTagType(taskStatus)" effect="dark">
          {{ taskStatusText }}
        </el-tag>
        <el-button :loading="loadingModels" @click="refreshAll">刷新状态</el-button>
      </div>
    </div>

    <el-row :gutter="12" class="summary-row">
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card class="summary-card">
          <div class="summary-label">当前在线模型</div>
          <div class="summary-value">{{ currentModelLabel }}</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card class="summary-card">
          <div class="summary-label">候选最佳模型</div>
          <div class="summary-value">{{ bestCandidateLabel }}</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card class="summary-card">
          <div class="summary-label">当前任务</div>
          <div class="summary-value">{{ taskSummaryLabel }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="12" class="section-row">
      <el-col :xs="24">
        <el-card class="panel-card">
          <template #header>
            <div class="panel-header">
              <h3>重建推理</h3>
              <el-tag type="info" effect="plain">默认 top_n = 10，最大 20</el-tag>
            </div>
          </template>

          <p class="panel-description">
            管理员可选择模型并执行一次全量推理，页面会实时刷新任务进度和处理统计。
          </p>

          <el-form :model="inferForm" label-position="top" class="infer-form">
            <el-row :gutter="12">
              <el-col :xs="24" :md="14">
                <el-form-item label="模型">
                  <el-select v-model="inferForm.model_type" placeholder="选择模型" style="width: 100%">
                    <el-option
                      v-for="item in modelSelectOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :xs="24" :md="6">
                <el-form-item label="推荐数量">
                  <el-input-number
                    v-model="inferForm.top_n"
                    :min="1"
                    :max="20"
                    :step="1"
                    controls-position="right"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              <el-col :xs="24" :md="4" class="infer-action-col">
                <el-form-item label="操作">
                  <el-button type="primary" :loading="inferLoading" style="width: 100%" @click="handleRunInference">
                    执行推理
                  </el-button>
                </el-form-item>
              </el-col>
            </el-row>
          </el-form>

          <el-alert v-if="inferResult" :title="inferResultTitle" :type="inferResultType" show-icon :closable="false">
            <template #default>
              <el-progress
                v-if="typeof inferResult.progress === 'number'"
                :percentage="Math.max(0, Math.min(100, inferResult.progress))"
                :status="inferResult.status === 'failed' ? 'exception' : (inferResult.status === 'completed' ? 'success' : '')"
                class="infer-progress"
              />
              <div class="result-list">
                <div>处理用户数: {{ inferResult.total_users ?? inferResult.users_count ?? '-' }}</div>
                <div>已处理: {{ inferResult.processed_users ?? '-' }} / {{ inferResult.total_users ?? '-' }}</div>
                <div>任务ID: {{ inferResult.task_id ?? '-' }}</div>
                <div>任务状态: {{ inferResult.status ?? '-' }}</div>
                <div v-if="inferElapsedText">运行耗时: {{ inferElapsedText }}</div>
                <div v-if="inferResult.model_version">模型版本: {{ inferResult.model_version }}</div>
                <div v-if="inferResult.error_message" class="error-text">错误: {{ inferResult.error_message }}</div>
              </div>
            </template>
          </el-alert>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="12" class="section-row">
      <el-col :xs="24" :lg="12">
        <el-card class="panel-card">
          <template #header>
            <div class="panel-header">
              <h3>自动调参训练</h3>
              <el-tag type="info" effect="plain">手动触发</el-tag>
            </div>
          </template>

          <p class="panel-description">
            点击后按预设小网格自动训练 NCF，系统会按验证集 RMSE 选出候选最佳模型。
          </p>

          <el-descriptions :column="1" border class="compact-descriptions">
            <el-descriptions-item label="固定参数策略">小网格搜索 + 早停 + 保存最佳轮次</el-descriptions-item>
            <el-descriptions-item label="推荐模型数">以当前用户数据为准，最终只保留最佳模型</el-descriptions-item>
          </el-descriptions>

          <div class="panel-actions">
            <el-button type="primary" :loading="autoTuneLoading" @click="handleTriggerAutoTune">开始自动调参</el-button>
            <el-tag v-if="activeTaskId" type="warning" effect="plain">Task: {{ activeTaskId }}</el-tag>
          </div>

          <div v-if="currentTask" class="task-box">
            <div class="task-line"><span class="task-key">状态</span><span>{{ taskStatusText }}</span></div>
            <div class="task-line"><span class="task-key">进度</span><span>{{ currentTask.progress || 0 }}%</span></div>
            <div class="task-line"><span class="task-key">模型</span><span>{{ currentTask.model_type || '-' }}</span></div>
            <div class="task-line" v-if="currentTask.error_message">
              <span class="task-key">错误</span><span class="error-text">{{ currentTask.error_message }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card class="panel-card">
          <template #header>
            <div class="panel-header">
              <h3>模型管理</h3>
              <el-tag type="success" effect="plain">切换 / 删除 / 重建</el-tag>
            </div>
          </template>

          <p class="panel-description">
            选择候选模型激活为当前在线模型，支持删除非当前模型，或执行离线推荐重建。
          </p>

          <el-table :data="models" v-loading="loadingModels" stripe size="small" class="model-table">
            <el-table-column prop="name" label="模型" min-width="140" />
            <el-table-column prop="version" label="版本" width="90" />
            <el-table-column label="状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="row.status?.all_files_exist ? 'success' : 'danger'" effect="dark" size="small">
                  {{ row.status?.all_files_exist ? '可用' : '缺失' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="默认" width="80" align="center">
              <template #default="{ row }">
                <el-tag v-if="row.type === currentModelType" type="warning" effect="plain" size="small">当前</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" align="center">
              <template #default="{ row }">
                <div class="panel-actions">
                  <el-button
                    size="small"
                    type="primary"
                    :disabled="row.type === currentModelType || !row.status?.all_files_exist"
                    @click="handleActivateModel(row.type)"
                  >
                    激活
                  </el-button>
                  <el-button
                    size="small"
                    type="danger"
                    plain
                    :disabled="row.type === currentModelType"
                    @click="handleDeleteModel(row)"
                  >
                    删除
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  activateRecommendationModel,
  deleteRecommendationModel,
  getBestRecommendationCandidate,
  getRecommendationAutoTuneTask,
  getRecommendationCurrentTask,
  getRecommendationTaskStatus,
  getRecommendationModels,
  rebuildRecommendationCache,
  runRecommendationInference,
  triggerRecommendationAutoTune
} from '@/api/recommendationAdmin'

const loadingModels = ref(false)
const autoTuneLoading = ref(false)
const inferLoading = ref(false)
const models = ref([])
const currentModelType = ref('')
const bestCandidate = ref(null)
const currentTask = ref(null)
const activeTaskId = ref('')
const inferResult = ref(null)
const inferTaskId = ref('')
const pollTimer = ref(null)
const nowTs = ref(Date.now())

const inferForm = reactive({
  model_type: '',
  top_n: 10
})

const taskStatus = computed(() => currentTask.value?.status || 'idle')

const modelSelectOptions = computed(() => models.value.map((item) => ({
  value: item.type,
  label: `${item.name}${item.type === currentModelType.value ? '（当前）' : ''}`
})))

const currentModelLabel = computed(() => {
  const current = models.value.find((item) => item.type === currentModelType.value)
  return current ? `${current.name} (${current.version || current.type})` : currentModelType.value || '-'
})

const bestCandidateLabel = computed(() => {
  if (!bestCandidate.value) return '-'
  return `${bestCandidate.value.name || bestCandidate.value.model_type || '-'} / ${bestCandidate.value.best_val_rmse ?? bestCandidate.value.val_rmse ?? '-'}`
})

const taskSummaryLabel = computed(() => !currentTask.value ? '无运行中任务' : `${taskStatusText.value} / ${currentTask.value.model_type || '-'}`)

const taskStatusText = computed(() => ({ pending: '等待中', running: '运行中', completed: '已完成', failed: '失败', idle: '空闲' }[taskStatus.value] || taskStatus.value))

const inferResultTitle = computed(() => {
  if (!inferResult.value) return ''
  if (inferResult.value.status === 'running') return '推理执行中'
  if (inferResult.value.status === 'failed') return '推理失败'
  if (inferResult.value.status === 'completed') return '推理完成'
  return inferResult.value.message || '推理已启动'
})

const inferResultType = computed(() => {
  if (!inferResult.value) return 'info'
  if (inferResult.value.status === 'failed') return 'error'
  if (inferResult.value.status === 'completed') return 'success'
  return 'info'
})

const inferElapsedText = computed(() => {
  const start = inferResult.value?.start_time
  if (!start) return ''
  const startMs = Date.parse(/([zZ]|[+-]\d{2}:\d{2})$/.test(start) ? start : `${start}Z`)
  if (Number.isNaN(startMs)) return ''
  const endMs = inferResult.value?.end_time
    ? Date.parse(/([zZ]|[+-]\d{2}:\d{2})$/.test(inferResult.value.end_time) ? inferResult.value.end_time : `${inferResult.value.end_time}Z`)
    : nowTs.value
  const sec = Math.max(0, Math.floor((endMs - startMs) / 1000))
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = sec % 60
  return h > 0 ? `${h}小时${m}分${s}秒` : `${m}分${s}秒`
})

const taskStatusTagType = (status) => ({ pending: 'warning', running: 'primary', completed: 'success', failed: 'danger', idle: 'info' }[status || 'idle'] || 'info')

const normalizeModels = (payload) => {
  const list = payload?.models || payload?.data?.models || []
  currentModelType.value = payload?.current_model || payload?.data?.current_model || currentModelType.value
  models.value = list.map((item) => ({ ...item, status: item.status || {} }))
  if (!inferForm.model_type) inferForm.model_type = currentModelType.value || models.value[0]?.type || ''
}

const normalizeBestCandidate = (payload) => { bestCandidate.value = payload?.data || payload?.best_candidate || payload || null }

const normalizeTask = (payload) => {
  currentTask.value = payload?.data || payload || null
  if (currentTask.value?.task_id) activeTaskId.value = currentTask.value.task_id
}

const refreshModels = async () => {
  loadingModels.value = true
  try {
    const [modelRes, bestRes] = await Promise.all([getRecommendationModels(), getBestRecommendationCandidate().catch(() => null)])
    normalizeModels(modelRes.data || modelRes)
    if (bestRes) normalizeBestCandidate(bestRes.data || bestRes)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '加载模型信息失败')
  } finally {
    loadingModels.value = false
  }
}

const refreshTask = async () => {
  if (!activeTaskId.value) return
  try {
    const res = await getRecommendationAutoTuneTask(activeTaskId.value)
    normalizeTask(res.data || res)
    if (currentTask.value?.status && ['completed', 'failed'].includes(currentTask.value.status)) {
      activeTaskId.value = ''
      if (!inferTaskId.value) stopPolling()
    }
  } catch (error) {
    activeTaskId.value = ''
    if (!inferTaskId.value) stopPolling()
    ElMessage.error(error?.response?.data?.detail || '获取自动调参任务状态失败')
  }
}

const refreshInferTask = async () => {
  if (!inferTaskId.value) return
  try {
    const res = await getRecommendationTaskStatus(inferTaskId.value)
    const data = res.data?.data || res.data || {}
    inferResult.value = { ...inferResult.value, ...data }
    if (['completed', 'failed'].includes(data.status)) {
      if (currentTask.value?.task_id === data.task_id) currentTask.value = null
      inferTaskId.value = ''
    } else if (data.task_id) {
      currentTask.value = { ...data }
    }
  } catch (error) {
    if (Number(error?.response?.status || 0) === 404) {
      inferTaskId.value = ''
      return
    }
    ElMessage.error(error?.response?.data?.detail || '获取推理任务状态失败')
  }
}

const recoverRunningInferenceTask = async () => {
  if (inferTaskId.value) return
  try {
    const res = await getRecommendationCurrentTask()
    const data = res.data?.data || res.data || null
    if (!data?.task_id || data.status !== 'running') return
    inferTaskId.value = data.task_id
    inferResult.value = { ...inferResult.value, ...data }
    currentTask.value = { ...data }
  } catch {
    // ignore
  }
}

const startPolling = () => {
  stopPolling()
  pollTimer.value = window.setInterval(async () => {
    nowTs.value = Date.now()
    await refreshTask()
    await refreshInferTask()
    if (!activeTaskId.value && !inferTaskId.value) stopPolling()
  }, 2000)
}

const stopPolling = () => {
  if (pollTimer.value) {
    window.clearInterval(pollTimer.value)
    pollTimer.value = null
  }
}

const refreshCurrentTask = async () => {
  if (!activeTaskId.value) return
  try {
    const res = await getRecommendationAutoTuneTask(activeTaskId.value)
    normalizeTask(res.data || res)
  } catch {
    // ignore
  }
}

const refreshAll = async () => { await Promise.all([refreshModels(), refreshCurrentTask(), refreshInferTask()]) }

const handleTriggerAutoTune = async () => {
  autoTuneLoading.value = true
  try {
    const res = await triggerRecommendationAutoTune({})
    const data = res.data || res
    activeTaskId.value = data?.task_id || data?.data?.task_id || ''
    ElMessage.success('自动调参任务已启动')
    await refreshCurrentTask()
    startPolling()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '启动自动调参失败')
  } finally {
    autoTuneLoading.value = false
  }
}

const handleActivateModel = async (modelType) => {
  try {
    await activateRecommendationModel(modelType)
    ElMessage.success(`模型 ${modelType} 已激活`)
    await refreshModels()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '激活模型失败')
  }
}

const handleDeleteModel = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除模型“${row.name}”吗？该操作不可恢复。`, '删除确认', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消'
    })
    await deleteRecommendationModel(row.type)
    ElMessage.success(`模型 ${row.name} 已删除`)
    await refreshModels()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.detail || '删除模型失败')
  }
}

const handleRunInference = async () => {
  if (!inferForm.model_type) return ElMessage.warning('请先选择模型')
  if (inferForm.top_n < 1 || inferForm.top_n > 20) return ElMessage.warning('推荐数量必须在 1 到 20 之间')

  inferLoading.value = true
  try {
    const res = await runRecommendationInference({ model_type: inferForm.model_type, top_n: inferForm.top_n })
    const data = res.data?.data || res.data || {}
    inferTaskId.value = data.task_id || ''
    inferResult.value = {
      message: res.data?.message || '推理已启动',
      status: 'running',
      task_id: inferTaskId.value,
      model_type: data.model_type,
      top_n: data.top_n
    }
    if (inferTaskId.value) {
      await refreshInferTask()
      startPolling()
    }
    ElMessage.success('推理任务已启动')
  } catch (error) {
    inferResult.value = null
    ElMessage.error(error?.response?.data?.detail || '执行推理失败')
  } finally {
    inferLoading.value = false
  }
}

onMounted(async () => {
  nowTs.value = Date.now()
  await refreshModels()
  await refreshCurrentTask()
  await recoverRunningInferenceTask()
  if (currentTask.value?.status === 'running' || inferTaskId.value) startPolling()
})

onBeforeUnmount(() => { stopPolling() })
</script>
<style scoped>
.recommendation-models-view {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.summary-row,
.section-row {
  margin-bottom: 0;
}

.summary-card,
.panel-card {
  border: 1px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  background: linear-gradient(160deg, rgba(31, 31, 31, 0.9), rgba(18, 18, 18, 0.84));
  box-shadow: 0 8px 18px rgba(0, 0, 0, 0.24);
}

.summary-card :deep(.el-card__body) {
  padding: 16px;
}

.summary-label {
  color: var(--text-secondary);
  font-size: 12px;
  margin-bottom: 8px;
}

.summary-value {
  color: var(--text-primary);
  font-size: 18px;
  font-weight: 700;
  word-break: break-word;
}

.panel-card :deep(.el-card__header) {
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.panel-card :deep(.el-card__body) {
  padding: 16px;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.panel-header h3 {
  margin: 0;
  color: var(--text-primary);
  font-size: 18px;
}

.panel-description {
  margin: 0 0 14px;
  color: var(--text-secondary);
  line-height: 1.7;
}

.compact-descriptions {
  margin-bottom: 14px;
}

.panel-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.panel-actions-bottom {
  margin-top: 12px;
}

.task-box {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(255, 255, 255, 0.03);
}

.task-line {
  display: flex;
  gap: 10px;
  margin-bottom: 8px;
  color: var(--text-primary);
}

.task-line:last-child {
  margin-bottom: 0;
}

.task-key {
  width: 56px;
  color: var(--text-secondary);
  flex: 0 0 auto;
}

.error-text {
  color: #ff8b8b;
  word-break: break-word;
}

.model-table {
  margin-top: 8px;
}

.infer-form {
  margin-top: 6px;
}

.infer-action-col {
  display: flex;
  align-items: flex-end;
}

.result-list {
  display: grid;
  gap: 6px;
  margin-top: 8px;
}

@media (max-width: 768px) {
  .panel-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>
