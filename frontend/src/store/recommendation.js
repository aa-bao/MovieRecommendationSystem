import { defineStore } from 'pinia'
import { recommendationAdminApi } from '@/api/recommendationAdmin'

export const useRecommendationStore = defineStore('recommendation', {
  state: () => ({
    models: [],
    currentModel: null,
    currentTask: null,
    taskHistory: [],
    loading: false,
    taskLoading: false
  }),

  getters: {
    getCurrentModel: (state) => {
      return state.currentModel || 'stacking'
    },

    getCurrentModelName: (state) => {
      const current = state.models.find(m => m.is_default)
      return current?.name || '未配置'
    },

    isTaskRunning: (state) => {
      return state.currentTask?.status === 'running'
    }
  },

  actions: {
    async loadModels() {
      this.loading = true
      try {
        const response = await recommendationAdminApi.getAvailableModels()
        this.models = response.data.models
        this.currentModel = response.data.current_model
      } catch (error) {
        console.error('Failed to load models:', error)
      } finally {
        this.loading = false
      }
    },

    async switchModel(modelType) {
      try {
        await recommendationAdminApi.activateModel(modelType)
        await this.loadModels()
      } catch (error) {
        console.error('Failed to switch model:', error)
        throw error
      }
    },

    async triggerTask(modelType = null) {
      this.taskLoading = true
      try {
        const response = await recommendationAdminApi.triggerRecommendationTask(modelType)
        await this.loadCurrentTask()
      } catch (error) {
        console.error('Failed to trigger task:', error)
        throw error
      } finally {
        this.taskLoading = false
      }
    },

    async loadCurrentTask() {
      try {
        const response = await recommendationAdminApi.getCurrentTaskStatus()
        this.currentTask = response.data
      } catch (error) {
        console.error('Failed to load current task:', error)
      }
    },

    async loadTaskHistory(limit = 10) {
      try {
        const response = await recommendationAdminApi.getTaskHistory(limit)
        this.taskHistory = response.data.tasks
      } catch (error) {
        console.error('Failed to load task history:', error)
      }
    },

    async refreshData() {
      await Promise.all([
        this.loadModels(),
        this.loadCurrentTask(),
        this.loadTaskHistory()
      ])
    }
  }
})