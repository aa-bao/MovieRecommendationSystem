import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'element-plus/theme-chalk/dark/css-vars.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
import './assets/styles/main.css'

const app = createApp(App)
const pinia = createPinia()

// Register Element Plus icons
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(pinia)
app.use(router)
app.use(ElementPlus, {
  // Enable dark mode by default
  zIndex: 3000,
  size: 'default',
})

// Apply dark theme to document
document.documentElement.classList.add('dark')

// 隐藏 Element Plus type.text 预弃用警告
app.config.warnHandler = (msg, vm, trace) => {
  if (msg.includes('type.text is about to be deprecated')) {
    return
  }
  console.warn(msg, vm, trace)
}

app.mount('#app')
