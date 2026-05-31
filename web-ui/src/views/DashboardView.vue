<template>
  <div class="space-y-6">
    <h2 class="text-xl font-bold text-gray-900">仪表盘</h2>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div class="card p-4">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">监控任务</p>
            <p class="text-2xl font-bold text-gray-900">{{ stats.total_tasks }}</p>
          </div>
          <ListTodo class="w-8 h-8 text-primary-400" />
        </div>
        <p class="text-xs text-gray-400 mt-1">{{ stats.enabled_tasks }} 个已启用</p>
      </div>

      <div class="card p-4">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">今日新增</p>
            <p class="text-2xl font-bold text-green-600">{{ stats.today_results }}</p>
          </div>
          <TrendingUp class="w-8 h-8 text-green-400" />
        </div>
        <p class="text-xs text-gray-400 mt-1">累计 {{ stats.total_results }} 条</p>
      </div>

      <div class="card p-4">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">降价房源</p>
            <p class="text-2xl font-bold text-accent-500">{{ stats.price_down_count }}</p>
          </div>
          <TrendingDown class="w-8 h-8 text-accent-400" />
        </div>
        <p class="text-xs text-gray-400 mt-1">近7天降价</p>
      </div>

      <div class="card p-4">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">推荐房源</p>
            <p class="text-2xl font-bold text-blue-600">{{ stats.recommended_results }}</p>
          </div>
          <ThumbsUp class="w-8 h-8 text-blue-400" />
        </div>
        <p class="text-xs text-gray-400 mt-1">AI 推荐</p>
      </div>
    </div>

    <!-- 最新推荐房源 -->
    <div class="card">
      <div class="px-4 py-3 border-b border-gray-100">
        <h3 class="font-medium text-gray-900">最新推荐房源</h3>
      </div>
      <div v-if="recentHouses.length === 0" class="p-8 text-center text-gray-400">
        暂无推荐房源
      </div>
      <div v-else class="divide-y divide-gray-100">
        <div
          v-for="house in recentHouses"
          :key="house.id"
          class="px-4 py-3 flex items-center hover:bg-gray-50 transition-colors"
        >
          <img
            v-if="house.image_url"
            :src="`/api/results/image-proxy?url=${encodeURIComponent(house.image_url)}`"
            class="w-16 h-12 rounded object-cover mr-3"
            @error="($event.target as HTMLImageElement).style.display = 'none'"
          />
          <div class="flex-1 min-w-0">
            <p class="text-sm font-medium text-gray-900 truncate">{{ house.title }}</p>
            <p class="text-xs text-gray-500 truncate">
              {{ house.district }} · {{ house.community }} · {{ house.rooms }} · {{ house.area }}㎡
            </p>
          </div>
          <div class="text-right ml-3">
            <p class="text-sm font-bold text-accent-500">{{ house.price_display }}</p>
            <p class="text-xs text-gray-400">{{ house.unit_price_display }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ListTodo, TrendingUp, TrendingDown, ThumbsUp } from 'lucide-vue-next'
import { dashboardApi } from '@/api/dashboard'
import type { DashboardStats, HouseResult } from '@/types'

const stats = ref<DashboardStats>({
  total_tasks: 0, enabled_tasks: 0, running_tasks: 0,
  total_results: 0, today_results: 0, recommended_results: 0, price_down_count: 0,
})
const recentHouses = ref<HouseResult[]>([])

onMounted(async () => {
  try {
    const [statsRes, recentRes] = await Promise.all([
      dashboardApi.stats(),
      dashboardApi.recentRecommended(10),
    ])
    stats.value = statsRes.data
    recentHouses.value = recentRes.data
  } catch (e) {
    console.error('Failed to load dashboard', e)
  }
})
</script>
