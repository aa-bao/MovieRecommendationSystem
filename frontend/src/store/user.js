import { defineStore } from 'pinia'
import { ref } from 'vue'
import { ratingsApi } from '@/api/ratings'
import { behaviorApi } from '@/api/behavior'
import { recommendationsApi } from '@/api/recommendations'
import { userApi } from '@/api/user'
import { commentLikesApi } from '@/api/commentLikes'

export const useUserStore = defineStore('user', () => {
  const myRatings = ref([])
  const behaviors = ref([])
  const stats = ref(null)
  const recommendations = ref([])
  const loading = ref(false)
  const likedComments = ref(new Set())
  // 标签页数据（统一存储）
  const tabsData = ref({
    collects: [],
    favorites: [],
    watches: [],
    histories: []
  })

  // Fetch my ratings
  const fetchMyRatings = async () => {
    loading.value = true
    try {
      const response = await ratingsApi.getMyRatings()
      myRatings.value = response.data?.items || []
    } catch (error) {
      console.error('Failed to fetch my ratings:', error)
      myRatings.value = []
    } finally {
      loading.value = false
    }
  }

  // Fetch behavior history
  const fetchBehaviors = async (behaviorType, page = 1) => {
    loading.value = true
    try {
      const params = { page, page_size: 100 } // 增加page_size以获取更多数据用于去重
      if (behaviorType) {
        params.behavior_type = behaviorType
      }
      const response = await behaviorApi.getBehaviors(params)
      // 去重：按电影ID去重，保留最新的记录
      const items = response.data.items || []
      const movieMap = new Map()
      items.forEach(item => {
        const existing = movieMap.get(item.movie_id)
        if (!existing || new Date(item.create_time) > new Date(existing.create_time)) {
          movieMap.set(item.movie_id, item)
        }
      })
      // 转换回数组并按时间倒序排序
      behaviors.value = Array.from(movieMap.values()).sort((a, b) =>
        new Date(b.create_time) - new Date(a.create_time)
      )
      return response.data
    } catch (error) {
      console.error('Failed to fetch behaviors:', error)
      return null
    } finally {
      loading.value = false
    }
  }

  // Fetch behavior stats
  const fetchStats = async () => {
    try {
      const response = await behaviorApi.getStats()
      stats.value = response.data
    } catch (error) {
      console.error('Failed to fetch stats:', error)
    }
  }

  // Fetch recommendations
  const fetchRecommendations = async (limit = 20) => {
    loading.value = true
    try {
      const response = await recommendationsApi.getRecommendations({ limit })
      recommendations.value = response.data
      return response.data
    } catch (error) {
      console.error('Failed to fetch recommendations:', error)
      return []
    } finally {
      loading.value = false
    }
  }

  // Track behavior
  const trackBehavior = async (movieId, behaviorType) => {
    try {
      await behaviorApi.createBehavior({
        movie_id: movieId,
        behavior_type: behaviorType
      })
    } catch (error) {
      console.error('Failed to track behavior:', error)
    }
  }

  // Cancel behavior
  const cancelBehavior = async (movieId, behaviorType) => {
    try {
      await behaviorApi.deleteBehavior(movieId, behaviorType)
    } catch (error) {
      console.error('Failed to cancel behavior:', error)
    }
  }

  // Update profile
  const updateProfile = async (data) => {
    loading.value = true
    try {
      const response = await userApi.updateProfile(data)
      const { useAuthStore } = await import('./auth')
      const authStore = useAuthStore()
      authStore.user = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      return true
    } catch (error) {
      console.error('Failed to update profile:', error)
      return false
    } finally {
      loading.value = false
    }
  }

  // Update password
  const updatePassword = async (data) => {
    loading.value = true
    try {
      await userApi.updatePassword(data)
      return true
    } catch (error) {
      console.error('Failed to update password:', error)
      return false
    } finally {
      loading.value = false
    }
  }

  // Upload avatar
  const uploadAvatar = async (file) => {
    loading.value = true
    try {
      const response = await userApi.uploadAvatar(file)
      const { useAuthStore } = await import('./auth')
      const authStore = useAuthStore()
      authStore.user = response.data.user
      localStorage.setItem('user', JSON.stringify(response.data.user))
      return response.data.url
    } catch (error) {
      console.error('Failed to upload avatar:', error)
      return null
    } finally {
      loading.value = false
    }
  }

  // 获取标签页数据
  const fetchTabsData = async (page = 1, pageSize = 20) => {
    loading.value = true
    try {
      const response = await behaviorApi.getBehaviorTabs(page, pageSize)
      tabsData.value = response.data
    } catch (error) {
      console.error('Failed to fetch tabs data:', error)
    } finally {
      loading.value = false
    }
  }

  // 更新标签页数据（通用方法）
  const updateTabData = (tabKey, movieData) => {
    // 检查是否已存在
    const existingIndex = tabsData.value[tabKey].findIndex(
      item => item.movie_id === movieData.movie_id
    )

    if (existingIndex > -1) {
      // 更新现有记录
      tabsData.value[tabKey][existingIndex] = movieData
    } else {
      // 添加新记录到顶部
      tabsData.value[tabKey].unshift(movieData)
    }
  }

  // 删除标签页数据
  const removeFromTab = (tabKey, movieId) => {
    tabsData.value[tabKey] = tabsData.value[tabKey].filter(
      item => item.movie_id !== movieId
    )
  }

  // Toggle comment like
  const toggleCommentLike = async (ratingId) => {
    try {
      const response = await commentLikesApi.toggleCommentLike(ratingId)
      if (response.data && response.data.data) {
        const { liked, like_count } = response.data.data

        // 更新点赞状态
        if (liked) {
          likedComments.value.add(ratingId)
        } else {
          likedComments.value.delete(ratingId)
        }

        return { liked, like_count }
      }
    } catch (error) {
      console.error('Failed to toggle comment like:', error)
      throw error
    }
  }

  // Get comment like status
  const getCommentLikeStatus = async (ratingId) => {
    try {
      const response = await commentLikesApi.getCommentLikeStatus(ratingId)
      if (response.data && response.data.data) {
        const { liked, like_count } = response.data.data

        // 更新点赞状态
        if (liked) {
          likedComments.value.add(ratingId)
        } else {
          likedComments.value.delete(ratingId)
        }

        return { liked, like_count }
      }
    } catch (error) {
      console.error('Failed to get comment like status:', error)
      throw error
    }
  }

  // Reset state
  const reset = () => {
    myRatings.value = []
    behaviors.value = []
    stats.value = null
    recommendations.value = []
    likedComments.value.clear()
    tabsData.value = {
      collects: [],
      favorites: [],
      watches: [],
      histories: []
    }
  }

  return {
    myRatings,
    behaviors,
    stats,
    recommendations,
    loading,
    likedComments,
    tabsData,
    fetchMyRatings,
    fetchBehaviors,
    fetchStats,
    fetchRecommendations,
    fetchTabsData,
    updateTabData,
    removeFromTab,
    trackBehavior,
    cancelBehavior,
    updateProfile,
    updatePassword,
    uploadAvatar,
    toggleCommentLike,
    getCommentLikeStatus,
    reset
  }
})
