<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h2 class="text-xl font-bold text-gray-900">房源结果</h2>
      <button @click="exportCsv" class="btn-secondary text-sm">
        <Download class="w-4 h-4 mr-1" /> 导出 CSV
      </button>
    </div>

    <!-- 筛选栏 -->
    <div class="card p-4">
      <div class="flex flex-wrap gap-3">
        <select v-model="filters.task_id" class="input w-auto">
          <option :value="null">全部任务</option>
          <option v-for="t in tasks" :key="t.id" :value="t.id">{{ t.task_name }}</option>
        </select>
        <select v-model="filters.house_type" class="input w-auto">
          <option value="">全部类型</option>
          <option value="ershoufang">二手房</option>
          <option value="xinfang">新房</option>
          <option value="zufang">租房</option>
        </select>
        <select v-model="filters.is_recommended" class="input w-auto">
          <option :value="null">全部</option>
          <option :value="true">推荐</option>
          <option :value="false">未推荐</option>
        </select>
        <input v-model="filters.keyword" class="input w-auto" placeholder="搜索关键词..." />
        <button @click="loadResults" class="btn-primary text-sm">搜索</button>
      </div>
    </div>

    <!-- 结果网格 -->
    <div v-if="results.length === 0" class="card p-8 text-center text-gray-400">
      暂无房源数据
    </div>
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="house in results"
        :key="house.id"
        class="card overflow-hidden hover:shadow-md transition-shadow cursor-pointer"
        @click="showDetail(house)"
      >
        <!-- 图片区 -->
        <div class="h-36 bg-gray-100 relative">
          <img
            v-if="house.image_url"
            :src="proxyImageUrl(house.image_url)"
            class="w-full h-full object-cover"
            @error="($event.target as HTMLImageElement).style.display = 'none'"
          />
          <div v-else class="flex items-center justify-center h-full text-gray-300">
            <Home class="w-12 h-12" />
          </div>
          <div class="absolute top-2 left-2 flex gap-1">
            <span class="badge-blue">{{ houseTypeLabel(house.house_type) }}</span>
            <span v-if="house.is_recommended" class="badge-green">推荐</span>
          </div>
        </div>
        <!-- 信息区 -->
        <div class="p-3">
          <h3 class="text-sm font-medium text-gray-900 truncate">{{ house.title }}</h3>
          <p class="text-xs text-gray-500 mt-1 truncate">
            {{ house.task_name }} · {{ house.district }} · {{ house.community }}
          </p>
          <div class="flex items-center justify-between mt-2">
            <span class="text-accent-500 font-bold text-sm">{{ house.price_display }}</span>
            <span class="text-xs text-gray-400">{{ house.unit_price_display }}</span>
          </div>
          <div class="flex gap-2 mt-2 text-xs text-gray-400">
            <span v-if="house.rooms">{{ house.rooms }}</span>
            <span v-if="house.area">{{ house.area }}㎡</span>
            <span v-if="house.orientation">{{ house.orientation }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > limit" class="flex justify-center space-x-2">
      <button @click="offset = Math.max(0, offset - limit)" :disabled="offset === 0" class="btn-secondary text-sm">上一页</button>
      <span class="py-2 px-4 text-sm text-gray-500">{{ Math.floor(offset / limit) + 1 }} / {{ Math.ceil(total / limit) }}</span>
      <button @click="offset += limit" :disabled="offset + limit >= total" class="btn-secondary text-sm">下一页</button>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="selectedHouse" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="selectedHouse = null">
      <div class="bg-white rounded-xl shadow-2xl w-full max-w-lg max-h-[80vh] overflow-y-auto">
        <div class="p-6">
          <div class="flex items-start justify-between">
            <h3 class="text-lg font-bold text-gray-900 pr-4">{{ selectedHouse.title }}</h3>
            <button @click="selectedHouse = null" class="text-gray-400 hover:text-gray-600">
              <X class="w-5 h-5" />
            </button>
          </div>

          <div class="mt-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-2xl font-bold text-accent-500">{{ selectedHouse.price_display }}</span>
              <span class="text-sm text-gray-400">{{ selectedHouse.unit_price_display }}</span>
            </div>

            <div class="grid grid-cols-2 gap-3 text-sm">
              <div><span class="text-gray-500">户型：</span>{{ selectedHouse.rooms || '-' }}</div>
              <div><span class="text-gray-500">面积：</span>{{ selectedHouse.area ? selectedHouse.area + '㎡' : '-' }}</div>
              <div><span class="text-gray-500">楼层：</span>{{ selectedHouse.floor || '-' }}</div>
              <div><span class="text-gray-500">朝向：</span>{{ selectedHouse.orientation || '-' }}</div>
              <div><span class="text-gray-500">装修：</span>{{ selectedHouse.decoration || '-' }}</div>
              <div><span class="text-gray-500">楼龄：</span>{{ selectedHouse.building_age || '-' }}</div>
              <div><span class="text-gray-500">小区：</span>{{ selectedHouse.community || '-' }}</div>
              <div><span class="text-gray-500">区域：</span>{{ selectedHouse.district || '-' }}</div>
              <div class="col-span-2"><span class="text-gray-500">地址：</span>{{ selectedHouse.address || '-' }}</div>
            </div>

            <div v-if="selectedHouse.ai_summary" class="bg-blue-50 rounded-lg p-3 mt-3">
              <p class="text-sm font-medium text-blue-800 mb-1">AI 分析</p>
              <p class="text-sm text-blue-700">{{ selectedHouse.ai_summary }}</p>
            </div>

            <a
              v-if="selectedHouse.link"
              :href="selectedHouse.link"
              target="_blank"
              class="btn-primary w-full text-center mt-4 block"
            >
              在贝壳查看详情
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { Home, Download, X } from 'lucide-vue-next'
import { resultsApi } from '@/api/results'
import { tasksApi } from '@/api/tasks'
import type { HouseResult, Task } from '@/types'
import { houseTypeLabel } from '@/lib/utils'

const results = ref<HouseResult[]>([])
const total = ref(0)
const limit = 12
const offset = ref(0)
const selectedHouse = ref<HouseResult | null>(null)
const tasks = ref<Task[]>([])

const filters = ref({
  task_id: null as number | null,
  house_type: '',
  is_recommended: null as boolean | null,
  keyword: '',
})

async function loadTasks() {
  try {
    const res = await tasksApi.list()
    tasks.value = res.data
  } catch (e) {
    console.error('Failed to load tasks', e)
  }
}

async function loadResults() {
  try {
    const params: any = {
      task_id: filters.value.task_id ?? undefined,
      house_type: filters.value.house_type || undefined,
      is_recommended: filters.value.is_recommended ?? undefined,
      keyword: filters.value.keyword || undefined,
      limit,
      offset: offset.value,
    }
    const res = await resultsApi.list(params)
    results.value = res.data.items
    total.value = res.data.total
  } catch (e) {
    console.error('Failed to load results', e)
  }
}

function showDetail(house: HouseResult) {
  selectedHouse.value = house
}

function proxyImageUrl(url: string): string {
  if (!url) return ''
  // 通过后端代理请求图片，绕过贝壳 CDN 防盗链
  return `/api/results/image-proxy?url=${encodeURIComponent(url)}`
}

async function exportCsv() {
  try {
    const res = await resultsApi.exportCsv({
      task_id: filters.value.task_id ?? undefined,
      task_name: undefined,
      keyword: filters.value.keyword || undefined,
      is_recommended: filters.value.is_recommended ?? undefined,
      house_type: filters.value.house_type || undefined,
    })
    const url = URL.createObjectURL(res.data as Blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'housewatch_results.csv'
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    console.error('Failed to export CSV', e)
  }
}

watch(offset, loadResults)
onMounted(() => {
  loadTasks()
  loadResults()
})
</script>
