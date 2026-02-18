import { defineStore } from 'pinia'
import { ref } from 'vue'
import { moviesApi } from '@/api/movies'

export const useMoviesStore = defineStore('movies', () => {
  const movies = ref([])
  const currentMovie = ref(null)
  const hotMovies = ref([])
  const categories = ref([])
  const loading = ref(false)
  const total = ref(0)
  const currentPage = ref(1)
  const pageSize = ref(20)
  const totalPages = ref(0)

  // Fetch movies
  const fetchMovies = async (params = {}) => {
    loading.value = true
    try {
      const response = await moviesApi.getMovies({
        page: currentPage.value,
        page_size: pageSize.value,
        ...params
      })

      movies.value = response.data.items
      total.value = response.data.total
      currentPage.value = response.data.page
      pageSize.value = response.data.page_size
      totalPages.value = response.data.total_pages
    } catch (error) {
      console.error('Failed to fetch movies:', error)
    } finally {
      loading.value = false
    }
  }

  // Fetch movie detail
  const fetchMovieDetail = async (id) => {
    loading.value = true
    try {
      const response = await moviesApi.getMovieDetail(id)
      currentMovie.value = response.data
      return response.data
    } catch (error) {
      console.error('Failed to fetch movie detail:', error)
      return null
    } finally {
      loading.value = false
    }
  }

  // Fetch hot movies
  const fetchHotMovies = async (limit = 10) => {
    try {
      const response = await moviesApi.getHotMovies(limit)
      hotMovies.value = response.data
      return response.data
    } catch (error) {
      console.error('Failed to fetch hot movies:', error)
      return []
    }
  }

  // Fetch categories
  const fetchCategories = async () => {
    try {
      const response = await moviesApi.getCategories()
      console.log('Categories response:', response)
      console.log('Categories data:', response.data)
      // 后端返回的格式是 { "data": ["剧情", "动画", "奇幻", ...] }
      categories.value = response.data.data || []
      return response.data.data || []
    } catch (error) {
      console.error('Failed to fetch categories:', error)
      return []
    }
  }

  // Set page
  const setPage = (page) => {
    currentPage.value = page
  }

  // Reset state
  const reset = () => {
    movies.value = []
    currentMovie.value = null
    total.value = 0
    currentPage.value = 1
    totalPages.value = 0
  }

  return {
    movies,
    currentMovie,
    hotMovies,
    categories,
    loading,
    total,
    currentPage,
    pageSize,
    totalPages,
    fetchMovies,
    fetchMovieDetail,
    fetchHotMovies,
    fetchCategories,
    setPage,
    reset
  }
})
