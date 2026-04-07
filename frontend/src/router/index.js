import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/auth',
    name: 'Auth',
    component: () => import('@/views/AuthView.vue'),
    meta: { title: '登录/注册' }
  },
  {
    path: '/movies',
    name: 'Movies',
    component: () => import('@/views/MoviesView.vue'),
    meta: { title: '电影列表' }
  },
  {
    path: '/movies/:id',
    name: 'MovieDetail',
    component: () => import('@/views/MovieDetailView.vue'),
    meta: { title: '电影详情' }
  },
  {
    path: '/recommendations',
    name: 'Recommendations',
    component: () => import('@/views/RecommendationsView.vue'),
    meta: { title: '为您推荐', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/ProfileView.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  // 管理后台路由
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: { title: '管理后台', requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/DashboardView.vue'),
        meta: { title: '数据概览' }
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/UsersView.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'movies',
        name: 'AdminMovies',
        component: () => import('@/views/admin/MoviesView.vue'),
        meta: { title: '电影管理' }
      },
      {
        path: 'ratings',
        name: 'AdminRatings',
        component: () => import('@/views/admin/RatingsView.vue'),
        meta: { title: '评分与评论管理' }
      },
      {
        path: 'banners',
        name: 'AdminBanners',
        component: () => import('@/views/admin/BannersView.vue'),
        meta: { title: '轮播图管理' }
      },
      {
        path: 'recommendation-models',
        name: 'AdminRecommendationModels',
        component: () => import('@/views/admin/RecommendationModelsView.vue'),
        meta: { title: '推荐模型管理' }
      },
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard
router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()

  // Wait for auth initialization
  if (!authStore.initialized) {
    await authStore.initAuth()
  }

  // Check if route requires auth
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/auth')
    return
  }

  // Check if route requires admin
  if (to.meta.requiresAdmin && !authStore.user?.is_admin) {
    next('/')
    return
  }

  // Redirect authenticated users away from auth page
  if (to.name === 'Auth' && authStore.isAuthenticated) {
    next('/')
    return
  }

  // Update document title
  if (to.meta.title) {
    document.title = `${to.meta.title} - 电影推荐系统`
  }

  next()
})

export default router
