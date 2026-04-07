import api from './index'

export const getRecommendationModels = () => {
  return api.get('/admin/recommendation-models/models')
}

export const getBestRecommendationCandidate = () => {
  return api.get('/admin/recommendation-models/training/best-candidate')
}

export const triggerRecommendationAutoTune = (data = {}) => {
  return api.post('/admin/recommendation-models/training/auto-tune', data)
}

export const getRecommendationAutoTuneTask = (taskId) => {
  return api.get(`/admin/recommendation-models/training/tasks/${taskId}`)
}

export const getRecommendationTaskStatus = (taskId) => {
  return api.get(`/admin/recommendation-models/tasks/${taskId}/status`)
}

export const getRecommendationCurrentTask = () => {
  return api.get('/admin/recommendation-models/tasks/current')
}

export const activateRecommendationModel = (modelType) => {
  return api.put(`/admin/recommendation-models/models/${modelType}/activate`)
}

export const deleteRecommendationModel = (modelType) => {
  return api.delete(`/admin/recommendation-models/models/${modelType}`)
}

export const rebuildRecommendationCache = (data = {}) => {
  return api.post('/admin/recommendation-models/rebuild-offline', data)
}

export const runRecommendationInference = (data = {}) => {
  return api.post('/admin/recommendation-models/infer', data)
}

export const recommendationAdminApi = {
  getRecommendationModels,
  getBestRecommendationCandidate,
  triggerRecommendationAutoTune,
  getRecommendationAutoTuneTask,
  getRecommendationTaskStatus,
  getRecommendationCurrentTask,
  activateRecommendationModel,
  deleteRecommendationModel,
  rebuildRecommendationCache,
  runRecommendationInference
}
