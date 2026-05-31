<template>
  <div class="min-h-screen bg-gray-50">
    <!-- 顶部导航栏 -->
    <header class="bg-primary-900 text-white shadow-lg">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-14">
          <div class="flex items-center space-x-3">
            <Home class="w-6 h-6 text-accent-400" />
            <h1 class="text-lg font-bold">HouseWatch</h1>
            <span class="text-xs text-primary-300 hidden sm:inline">贝壳房源智能监控</span>
          </div>
          <nav class="flex items-center space-x-1">
            <router-link
              v-for="item in navItems"
              :key="item.path"
              :to="item.path"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
              :class="$route.path === item.path || (item.path !== '/' && $route.path.startsWith(item.path)) ? 'bg-primary-800 text-white' : 'text-primary-200 hover:bg-primary-800 hover:text-white'"
            >
              <component :is="item.icon" class="w-4 h-4 inline mr-1" />
              <span class="hidden sm:inline">{{ item.label }}</span>
            </router-link>
            <button @click="logout" class="ml-4 px-3 py-2 text-sm text-primary-300 hover:text-white">
              <LogOut class="w-4 h-4" />
            </button>
          </nav>
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { Home, LayoutDashboard, ListTodo, Search, ScrollText, Settings, LogOut } from 'lucide-vue-next'
import { useAuth } from '@/composables/useAuth'

const { logout } = useAuth()

const navItems = [
  { path: '/', label: '仪表盘', icon: LayoutDashboard },
  { path: '/tasks', label: '任务', icon: ListTodo },
  { path: '/results', label: '房源', icon: Search },
  { path: '/logs', label: '日志', icon: ScrollText },
  { path: '/settings', label: '设置', icon: Settings },
]
</script>
