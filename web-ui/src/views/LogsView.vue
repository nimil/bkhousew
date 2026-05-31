<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h2 class="text-xl font-bold text-gray-900">运行日志</h2>
      <button @click="cleanupLogs" class="btn-secondary text-sm">
        <Trash2 class="w-4 h-4 mr-1" /> 清理旧日志
      </button>
    </div>

    <!-- 筛选 -->
    <div class="card p-4">
      <div class="flex flex-wrap gap-3">
        <select v-model="filters.task_name" class="input w-auto">
          <option value="">全部任务</option>
          <option v-for="name in taskNames" :key="name" :value="name">{{ name }}</option>
        </select>
        <select v-model="filters.level" class="input w-auto">
          <option value="">全部级别</option>
          <option value="INFO">INFO</option>
          <option value="WARNING">WARNING</option>
          <option value="ERROR">ERROR</option>
        </select>
        <button @click="loadLogs" class="btn-primary text-sm">刷新</button>
      </div>
    </div>

    <!-- 日志列表 -->
    <div class="card">
      <div v-if="logs.length === 0" class="p-8 text-center text-gray-400">暂无日志</div>
      <div v-else class="divide-y divide-gray-100 max-h-[600px] overflow-y-auto">
        <div
          v-for="log in logs"
          :key="log.id"
          class="px-4 py-3 text-sm"
          :class="{
            'bg-red-50': log.level === 'ERROR',
            'bg-yellow-50': log.level === 'WARNING',
          }"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <span
                class="inline-block px-1.5 py-0.5 rounded text-xs font-mono mr-2"
                :class="{
                  'bg-red-100 text-red-700': log.level === 'ERROR',
                  'bg-yellow-100 text-yellow-700': log.level === 'WARNING',
                  'bg-blue-100 text-blue-700': log.level === 'INFO',
                }"
              >{{ log.level }}</span>
              <span class="text-gray-900">{{ log.message }}</span>
            </div>
            <span class="text-xs text-gray-400 ml-4 whitespace-nowrap">{{ formatTime(log.created_at) }}</span>
          </div>
          <div class="text-xs text-gray-400 mt-1">
            {{ log.task_name }} · {{ log.run_id }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Trash2 } from 'lucide-vue-next'
import { logsApi } from '@/api/logs'
import { tasksApi } from '@/api/tasks'
import type { TaskLog } from '@/types'
import { formatTime } from '@/lib/utils'

const logs = ref<TaskLog[]>([])
const taskNames = ref<string[]>([])

const filters = ref({
  task_name: '',
  level: '',
})

async function loadLogs() {
  try {
    const res = await logsApi.list({
      task_name: filters.value.task_name || undefined,
      level: filters.value.level || undefined,
      limit: 200,
    })
    logs.value = res.data.items
  } catch (e) {
    console.error('Failed to load logs', e)
  }
}

async function loadTaskNames() {
  try {
    const res = await tasksApi.list()
    taskNames.value = res.data.map(t => t.task_name)
  } catch {
    // ignore
  }
}

async function cleanupLogs() {
  try {
    await logsApi.cleanup()
    await loadLogs()
  } catch (e) {
    console.error('Failed to cleanup logs', e)
  }
}

onMounted(() => {
  loadLogs()
  loadTaskNames()
})
</script>
