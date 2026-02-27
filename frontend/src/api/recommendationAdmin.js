import api from './index'

/**
 * 推荐模型管理API接口
 */

export const recommendationAdminApi = {
  // 获取可用模型列表
  async getAvailableModels() {
    const response = await api.get('/admin/recommendations/models')
    return response
  },

  // 激活模型
  async activateModel(modelType) {
    const response = await api.put(`/admin/recommendations/models/${modelType}/activate`)
    return response
  },

  // 触发推荐任务
  async triggerRecommendationTask(modelType = null) {
    const params = modelType ? { model_type: modelType } : {}
    const response = await api.post('/admin/recommendations/tasks/trigger', {}, { params })
    return response
  },

  // 获取任务状态
  async getTaskStatus(taskId) {
    const response = await api.get(`/admin/recommendations/tasks/${taskId}/status`)
    return response
  },

  // 获取当前任务状态
  async getCurrentTaskStatus() {
    const response = await api.get('/admin/recommendations/tasks/current')
    return response
  },

  // 获取任务历史
  async getTaskHistory(limit = 10) {
    const response = await api.get('/admin/recommendations/tasks/history', {
      params: { limit }
    })
    return response
  }
}