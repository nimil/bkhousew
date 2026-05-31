import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import { routes } from './router'
import './assets/main.css'

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 导航守卫：未登录则跳转登录页
router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  if (to.matched.some(record => record.meta.requiresAuth) && !token) {
    next({ name: 'Login' })
  } else if (to.matched.some(record => record.meta.public) && token) {
    next({ path: '/' })
  } else {
    next()
  }
})

const app = createApp(App)
app.use(router)
app.mount('#app')
