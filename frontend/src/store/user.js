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
  // 鏍囩椤垫暟鎹紙缁熶竴瀛樺偍锛?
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
      const params = { page, page_size: 100 } // 澧炲姞page_size浠ヨ幏鍙栨洿澶氭暟鎹敤浜庡幓閲?
      if (behaviorType) {
        params.behavior_type = behaviorType
      }
      const response = await behaviorApi.getBehaviors(params)
      // 鍘婚噸锛氭寜鐢靛奖ID鍘婚噸锛屼繚鐣欐渶鏂扮殑璁板綍
      const items = response.data.items || []
      const movieMap = new Map()
      items.forEach(item => {
        const existing = movieMap.get(item.movie_id)
        if (!existing || new Date(item.create_time) > new Date(existing.create_time)) {
          movieMap.set(item.movie_id, item)
        }
      })
      // 杞崲鍥炴暟缁勫苟鎸夋椂闂村€掑簭鎺掑簭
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
      await behaviorApi.deleteBehavior(movieId, behaviorType, { silentError: true })
      return true
    } catch (error) {
      const status = error?.response?.status
      // Backend may already delete the record but still return 500.
      // Treat 404/500 as an idempotent-success delete for UI consistency.
      if (status === 404 || status === 500) return true
      return false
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

  // 鑾峰彇鏍囩椤垫暟鎹?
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

  // 鏇存柊鏍囩椤垫暟鎹紙閫氱敤鏂规硶锛?
  const updateTabData = (tabKey, movieData) => {
    // 妫€鏌ユ槸鍚﹀凡瀛樺湪
    const existingIndex = tabsData.value[tabKey].findIndex(
      item => item.movie_id === movieData.movie_id
    )

    if (existingIndex > -1) {
      // 鏇存柊鐜版湁璁板綍
      tabsData.value[tabKey][existingIndex] = movieData
    } else {
      // 娣诲姞鏂拌褰曞埌椤堕儴
      tabsData.value[tabKey].unshift(movieData)
    }
  }

  // 鍒犻櫎鏍囩椤垫暟鎹?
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

        // 鏇存柊鐐硅禐鐘舵€?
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

        // 鏇存柊鐐硅禐鐘舵€?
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

