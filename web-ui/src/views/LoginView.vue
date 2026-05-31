<template>
  <div class="min-h-screen bg-gradient-to-br from-primary-900 via-primary-800 to-primary-950 flex items-center justify-center px-4">
    <div class="w-full max-w-md">
      <!-- Logo 区域 -->
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-accent-500 rounded-2xl shadow-lg mb-4">
          <Home class="w-8 h-8 text-white" />
        </div>
        <h1 class="text-2xl font-bold text-white">HouseWatch</h1>
        <p class="text-primary-300 text-sm mt-1">贝壳房源智能监控</p>
      </div>

      <!-- 登录卡片 -->
      <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-8 shadow-xl border border-white/20">
        <form @submit.prevent="handleLogin">
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-primary-200 mb-1">用户名</label>
              <input
                v-model="username"
                type="text"
                class="w-full rounded-lg bg-white/10 border border-white/20 px-4 py-2.5 text-white placeholder:text-primary-400 focus:border-accent-400 focus:outline-none focus:ring-1 focus:ring-accent-400"
                placeholder="请输入用户名"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-primary-200 mb-1">密码</label>
              <input
                v-model="password"
                type="password"
                class="w-full rounded-lg bg-white/10 border border-white/20 px-4 py-2.5 text-white placeholder:text-primary-400 focus:border-accent-400 focus:outline-none focus:ring-1 focus:ring-accent-400"
                placeholder="请输入密码"
              />
            </div>
            <div v-if="error" class="text-red-400 text-sm">{{ error }}</div>
            <button
              type="submit"
              :disabled="loading"
              class="w-full rounded-lg bg-accent-500 px-4 py-2.5 text-white font-medium hover:bg-accent-600 transition-colors disabled:opacity-50"
            >
              {{ loading ? '登录中...' : '登 录' }}
            </button>
          </div>
        </form>
      </div>

      <p class="text-center text-primary-400 text-xs mt-6">HouseWatch v1.0.0</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Home } from 'lucide-vue-next'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { login } = useAuth()

const username = ref('admin')
const password = ref('admin123')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await login(username.value, password.value)
    router.push('/')
  } catch (e: any) {
    error.value = e.response?.data?.detail || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>
