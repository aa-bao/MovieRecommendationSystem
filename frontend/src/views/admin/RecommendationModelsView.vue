<template>
  <div class="recommendation-models-view">
    <div class="page-header">
      <h1>推荐模型管理</h1>
      <p>管理系统的推荐模型配置和任务调度</p>
    </div>

    <!-- 模型选择区域 -->
    <el-card class="model-selection-card">
      <template #header>
        <div class="card-header">
          <h3>模型选择</h3>
          <el-tag
            type="success"
            size="small"
          >
            当前使用: {{ currentModelName }}
          </el-tag>
        </div>
      </template>

      <div class="models-grid">
        <div
          v-for="model in models"
          :key="model.type"
          class="model-card"
          :class="{ active: model.is_default }"
        >
          <div class="model-header">
            <el-icon class="model-icon">
              <cpu v-if="model.type === 'svd'" />
              <data-analysis v-if="model.type === 'stacking'" />
              <trend-charts v-if="model.type === 'xgboost'" />
              <pie-chart v-if="model.type === 'lightgbm'" />
              <management v-if="model.type === 'catboost'" />
            </el-icon>
            <div class="model-info">
              <h4>{{ model.name }}</h4>
              <p class="version">版本: {{ model.version }}</p>
            </div>
            <el-switch
              v-model="model.is_default"
              @change="handleModelSwitch(model)"
              :disabled="loading || model.is_default"
            />
          </div>

          <p class="description">{{ model.description }}</p>

          <div class="model-status">
            <el-icon class="status-icon" :color="model.status.all_files_exist ? '#67c23a' : '#f56c6c'">
              <check v-if="model.status.all_files_exist" />
              <close v-else />
            </el-icon>
            <span class="status-text">
              {{ model.status.all_files_exist ? '文件完整' : '文件缺失' }}
            </span>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 任务管理区域 -->
    <el-row :gutter="20" class="task-section">
      <el-col :xs="24" :lg="12">
        <el-card class="task-control-card">
          <template #header>
            <h3>任务控制</h3>
          </template>

          <div class="task-controls">
            <el-button
              type="primary"
              size="large"
              :loading="taskLoading"
              :disabled="taskLoading || !currentTask || currentTask.status === 'running'"
              @click="triggerRecommendationTask"
              class="trigger-button"
            >
              <el-icon><refresh /></el-icon>
              {{ taskLoading ? '执行中...' : '更新推荐' }}
            </el-button>

            <div class="task-info" v-if="currentTask">
              <p class="task-status">
                <el-tag :type="getTaskStatusTagType(currentTask.status)">
                  {{ getTaskStatusText(currentTask.status) }}
                </el-tag>
              </p>
              <p class="task-time" v-if="currentTask.start_time">
                开始时间: {{ formatDate(currentTask.start_time) }}
              </p>
              <p class="task-progress" v-if="currentTask.status === 'running'">
                进度: {{ currentTask.progress }}% ({{ currentTask.processed_users }}/{{ currentTask.total_users }} 人)
              </p>
              <p class="task-error" v-if="currentTask.status === 'failed'">
                错误: {{ currentTask.error_message }}
              </p>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card class="task-history-card">
          <template #header>
            <h3>任务历史</h3>
          </template>

          <el-table
            :data="taskHistory"
            style="width: 100%"
            max-height="300"
            stripe
          >
            <el-table-column
              prop="start_time"
              label="任务时间"
              width="120"
              :formatter="formatTableDate"
            />
            <el-table-column
              prop="model_type"
              label="模型类型"
              width="100"
              :formatter="getModelTypeName"
            />
            <el-table-column
              prop="status"
              label="状态"
              width="80"
              :formatter="getTaskStatusText"
            />
            <el-table-column
              prop="total_users"
              label="用户数"
              width="80"
            />
            <el-table-column
              prop="progress"
              label="进度"
              width="80"
            />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import {
  Cpu,
  DataAnalysis,
  TrendCharts,
  PieChart,
  Management,
  Check,
  Close,
  Refresh
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { recommendationAdminApi } from '@/api/recommendationAdmin'
import { useRecommendationStore } from '@/store/recommendation'

const store = useRecommendationStore()

// 响应式数据
const models = ref([])
const currentTask = ref(null)
const taskHistory = ref([])
const loading = ref(false)
const taskLoading = ref(false)

// 计算属性
const currentModelName = computed(() => {
  const current = models.value.find(m => m.is_default)
  return current?.name || '未配置'
})

// 方法
const getTaskStatusTagType = (statusOrRow) => {
  let status = statusOrRow
  if (typeof statusOrRow === 'object') {
    status = statusOrRow.status
  }
  const types = {
    pending: 'warning',
    running: 'info',
    completed: 'success',
    failed: 'danger'
  }
  return types[status] || 'info'
}

const getTaskStatusText = (statusOrRow) => {
  let status = statusOrRow
  if (typeof statusOrRow === 'object') {
    status = statusOrRow.status
  }
  const texts = {
    pending: '待执行',
    running: '执行中',
    completed: '已完成',
    failed: '失败'
  }
  return texts[status] || '未知'
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString()
}

const formatTableDate = (row) => {
  return formatDate(row.start_time)
}

const getModelTypeName = (row) => {
  const modelNames = {
    svd: 'SVD',
    stacking: 'Stacking',
    xgboost: 'XGBoost',
    lightgbm: 'LightGBM',
    catboost: 'CatBoost'
  }
  return modelNames[row.model_type] || row.model_type
}

const loadData = async () => {
  loading.value = true
  try {
    console.log('Start loading models...')
    const [modelsResponse, taskResponse] = await Promise.all([
      recommendationAdminApi.getAvailableModels(),
      recommendationAdminApi.getCurrentTaskStatus()
    ])

    console.log('Models response:', modelsResponse)
    models.value = modelsResponse.data.models
    console.log('Loaded models:', models.value)
    currentTask.value = taskResponse.data

    // 加载任务历史
    const historyResponse = await recommendationAdminApi.getTaskHistory()
    taskHistory.value = historyResponse.data.tasks
  } catch (error) {
    console.error('Failed to load data:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const handleModelSwitch = async (model) => {
  try {
    await ElMessageBox.confirm(
      `确定要切换到 ${model.name} 模型吗？`,
      '模型切换',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await recommendationAdminApi.activateModel(model.type)
    ElMessage.success(`已切换到 ${model.name}`)

    // 更新数据
    await loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Model switch failed:', error)
      ElMessage.error('模型切换失败')
      // 恢复原来的状态
      model.is_default = false
      const current = models.value.find(m => m.is_default)
      if (current) {
        current.is_default = true
      }
    } else {
      model.is_default = false
    }
  }
}

const triggerRecommendationTask = async () => {
  try {
    await ElMessageBox.confirm(
      '这将重新计算所有用户的推荐列表，可能需要较长时间。确定要继续吗？',
      '确认更新',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    taskLoading.value = true
    const response = await recommendationAdminApi.triggerRecommendationTask()

    ElMessage.success('推荐任务已启动')
    await loadData()

    // 轮询任务状态
    const pollTaskStatus = async () => {
      const response = await recommendationAdminApi.getCurrentTaskStatus()
      currentTask.value = response.data

      if (currentTask.value?.status === 'running') {
        setTimeout(pollTaskStatus, 2000)
      } else {
        taskLoading.value = false
        await loadData()
      }
    }

    pollTaskStatus()
  } catch (error) {
    taskLoading.value = false
    if (error !== 'cancel') {
      console.error('Task trigger failed:', error)
      ElMessage.error('启动推荐任务失败')
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.recommendation-models-view {
  max-width: 1400px;
  margin: 0 auto;
  padding: 80px 20px 40px;
}

.page-header {
  margin-bottom: var(--space-2xl);
}

.page-header h1 {
  font-size: var(--text-3xl);
  font-weight: 700;
  color: var(--text-gold);
  margin-bottom: var(--space-xs);
}

.page-header p {
  color: var(--text-muted);
  margin: 0;
}

.model-selection-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  margin-bottom: var(--space-2xl);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: var(--text-primary);
}

.models-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--space-lg);
  margin-top: var(--space-md);
}

.model-card {
  background: var(--cinema-dark);
  border: 2px solid var(--cinema-silver);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  transition: all var(--transition-base);
  position: relative;
}

.model-card:hover {
  border-color: var(--gold-primary);
  box-shadow: var(--glow-gold);
  transform: translateY(-2px);
}

.model-card.active {
  border-color: var(--gold-primary);
  background: rgba(212, 175, 55, 0.05);
}

.model-header {
  display: flex;
  align-items: flex-start;
  gap: var(--space-md);
  margin-bottom: var(--space-md);
}

.model-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--cinema-gray);
  border-radius: var(--radius-md);
  font-size: 24px;
  color: var(--gold-primary);
}

.model-info {
  flex: 1;
}

.model-info h4 {
  margin: 0 0 var(--space-xs) 0;
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
}

.version {
  font-size: var(--text-sm);
  color: var(--text-muted);
  margin: 0;
}

.description {
  color: var(--text-secondary);
  line-height: 1.5;
  margin-bottom: var(--space-md);
}

.model-status {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  color: var(--text-muted);
}

.status-icon {
  font-size: 14px;
}

.status-text {
  font-size: var(--text-sm);
}

.task-section {
  margin-bottom: var(--space-2xl);
}

.task-control-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  height: 100%;
}

.task-controls {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.trigger-button {
  width: 100%;
  justify-content: center;
  gap: var(--space-xs);
}

.task-info {
  padding: var(--space-md);
  background: var(--cinema-dark);
  border-radius: var(--radius-md);
}

.task-info p {
  margin: 0 0 var(--space-sm) 0;
  font-size: var(--text-sm);
}

.task-error {
  color: var(--danger);
}

.task-history-card {
  background: var(--cinema-gray);
  border: 1px solid var(--cinema-silver);
  height: 100%;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .recommendation-models-view {
    padding-top: 60px;
  }

  .models-grid {
    grid-template-columns: 1fr;
  }
}
</style>