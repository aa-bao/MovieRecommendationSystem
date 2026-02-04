<template>
  <div id="app" class="app-container">
    <AppHeader />
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()

onMounted(async () => {
  // Initialize auth from localStorage and verify token
  await authStore.initAuth()
})
</script>

<style>
/* ==================== App 容器 ==================== */
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--cinema-black);
  position: relative;
}

/* 背景纹理 */
.app-container::before {
  content: '';
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background:
    radial-gradient(ellipse at top, rgba(212, 175, 55, 0.03) 0%, transparent 50%),
    var(--gradient-dark);
  pointer-events: none;
  z-index: 0;
}

/* ==================== 主内容区 ==================== */
.main-content {
  flex: 1;
  position: relative;
  z-index: 1;
}

/* ==================== 过渡动画 ==================== */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
