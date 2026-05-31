<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h2 class="text-xl font-bold text-gray-900">任务管理</h2>
      <button @click="showCreateForm = true" class="btn-primary">
        <Plus class="w-4 h-4 mr-1" /> 新建任务
      </button>
    </div>

    <!-- 任务列表 -->
    <div v-if="tasks.length === 0" class="card p-8 text-center text-gray-400">
      暂无任务，点击右上角新建任务开始监控
    </div>
    <div v-else class="grid gap-4">
      <div v-for="task in tasks" :key="task.id" class="card p-4">
        <div class="flex items-start justify-between">
          <div class="flex-1">
            <div class="flex items-center space-x-2">
              <h3 class="font-medium text-gray-900">{{ task.task_name }}</h3>
              <span :class="task.enabled ? 'badge-green' : 'badge-red'">
                {{ task.enabled ? '启用' : '禁用' }}
              </span>
              <span v-if="task.is_running" class="badge-blue">
                <Loader2 class="w-3 h-3 mr-1 animate-spin" />运行中
              </span>
            </div>
            <p class="text-sm text-gray-500 mt-1">
              {{ task.keyword || '无关键词' }} · {{ getCityLabel(task.city_code) }} · {{ houseTypeLabel(task.house_type) }}
            </p>
            <div class="flex flex-wrap gap-2 mt-2">
              <span v-if="task.min_price || task.max_price" class="badge-orange">
                {{ task.min_price || 0 }}-{{ task.max_price || '∞' }}万
              </span>
              <span v-if="task.rooms" class="badge-blue">{{ task.rooms }}</span>
              <span v-if="task.orientation" class="badge-blue">{{ task.orientation }}</span>
              <span v-if="task.decoration" class="badge-blue">{{ task.decoration }}</span>
              <span class="badge bg-gray-100 text-gray-600">
                <Clock class="w-3 h-3 mr-1" />{{ task.cron }}
              </span>
            </div>
          </div>
          <div class="flex items-center space-x-2">
            <button @click="toggleTask(task)" class="btn-secondary text-xs px-2 py-1">
              {{ task.enabled ? '禁用' : '启用' }}
            </button>
            <button
              @click="runTask(task.id)"
              :disabled="task.is_running"
              class="btn-primary text-xs px-2 py-1 disabled:opacity-50"
            >
              <Play class="w-3 h-3 mr-1" />运行
            </button>
            <button @click="deleteTask(task.id)" class="btn-danger text-xs px-2 py-1">
              <Trash2 class="w-3 h-3" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建任务弹窗 -->
    <div v-if="showCreateForm" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <div class="p-6 border-b border-gray-100">
          <h3 class="text-lg font-bold">新建监控任务</h3>
        </div>
        <div class="p-6 space-y-4">
          <!-- AI 创建 -->
          <div class="bg-primary-50 rounded-lg p-4">
            <label class="block text-sm font-medium text-primary-800 mb-2">AI 智能创建</label>
            <div class="flex space-x-2">
              <input v-model="aiDescription" class="input flex-1" placeholder="描述你的需求，如：北京海淀2室1厅500万以内的二手房" />
              <button @click="generateTask" :disabled="generating" class="btn-primary text-sm">
                {{ generating ? '生成中...' : 'AI 生成' }}
              </button>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">任务名称 *</label>
              <input v-model="form.task_name" class="input" placeholder="如：北京海淀二手房监控" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">搜索关键词</label>
              <input v-model="form.keyword" class="input" placeholder="如：地铁房" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">城市</label>
              <select v-model="form.city_code" class="input">
                <option v-for="c in CITY_OPTIONS" :key="c.value" :value="c.value">{{ c.label }}</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">房源类型</label>
              <select v-model="form.house_type" class="input">
                <option v-for="h in HOUSE_TYPE_OPTIONS" :key="h.value" :value="h.value">{{ h.label }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">最低价格(万)</label>
              <input v-model.number="form.min_price" type="number" class="input" placeholder="0" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">最高价格(万)</label>
              <input v-model.number="form.max_price" type="number" class="input" placeholder="不限" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">最小面积(㎡)</label>
              <input v-model.number="form.min_area" type="number" class="input" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">最大面积(㎡)</label>
              <input v-model.number="form.max_area" type="number" class="input" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">户型</label>
              <input v-model="form.rooms" class="input" placeholder="如：2室1厅" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">楼层</label>
              <select v-model="form.floor_type" class="input">
                <option v-for="f in FLOOR_TYPE_OPTIONS" :key="f.value" :value="f.value">{{ f.label }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">朝向</label>
              <select v-model="form.orientation" class="input">
                <option v-for="o in ORIENTATION_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">装修</label>
              <select v-model="form.decoration" class="input">
                <option v-for="d in DECORATION_OPTIONS" :key="d.value" :value="d.value">{{ d.label }}</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Cron 表达式</label>
              <input v-model="form.cron" class="input" placeholder="0 */2 * * *" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">最大页数</label>
              <input v-model.number="form.max_pages" type="number" min="1" max="20" class="input" />
            </div>
          </div>
        </div>

        <div class="p-6 border-t border-gray-100 flex justify-end space-x-3">
          <button @click="showCreateForm = false" class="btn-secondary">取消</button>
          <button @click="createTask" class="btn-primary">创建任务</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Plus, Play, Trash2, Clock, Loader2 } from 'lucide-vue-next'
import { tasksApi, type TaskCreateData } from '@/api/tasks'
import type { Task } from '@/types'
import { CITY_OPTIONS, HOUSE_TYPE_OPTIONS, FLOOR_TYPE_OPTIONS, ORIENTATION_OPTIONS, DECORATION_OPTIONS } from '@/types'
import { houseTypeLabel } from '@/lib/utils'

const tasks = ref<Task[]>([])
const showCreateForm = ref(false)
const generating = ref(false)
const aiDescription = ref('')

const form = ref<TaskCreateData>({
  task_name: '',
  keyword: '',
  city_code: 'bj',
  house_type: 'ershoufang',
  min_price: null,
  max_price: null,
  min_area: null,
  max_area: null,
  rooms: '',
  floor_type: '',
  orientation: '',
  decoration: '',
  cron: '0 */2 * * *',
  max_pages: 5,
  analyze_images: true,
  decision_mode: 'ai',
  enabled: true,
})

function getCityLabel(code: string): string {
  return CITY_OPTIONS.find(c => c.value === code)?.label || code
}

async function loadTasks() {
  try {
    const res = await tasksApi.list()
    tasks.value = res.data
  } catch (e) {
    console.error('Failed to load tasks', e)
  }
}

async function toggleTask(task: Task) {
  try {
    await tasksApi.toggle(task.id)
    await loadTasks()
  } catch (e) {
    console.error('Failed to toggle task', e)
  }
}

async function runTask(id: number) {
  try {
    await tasksApi.run(id)
    await loadTasks()
  } catch (e) {
    console.error('Failed to run task', e)
  }
}

async function deleteTask(id: number) {
  if (!confirm('确定删除此任务？')) return
  try {
    await tasksApi.delete(id)
    await loadTasks()
  } catch (e) {
    console.error('Failed to delete task', e)
  }
}

async function createTask() {
  if (!form.value.task_name) return
  try {
    await tasksApi.create(form.value)
    showCreateForm.value = false
    resetForm()
    await loadTasks()
  } catch (e) {
    console.error('Failed to create task', e)
  }
}

async function generateTask() {
  if (!aiDescription.value) return
  generating.value = true
  try {
    const res = await tasksApi.generate(aiDescription.value)
    const data = res.data
    form.value.task_name = data.task_name
    form.value.keyword = data.keyword
    form.value.city_code = data.city_code
    form.value.min_price = data.min_price
    form.value.max_price = data.max_price
    form.value.min_area = data.min_area
    form.value.max_area = data.max_area
    form.value.rooms = data.rooms
    form.value.floor_type = data.floor_type
    form.value.orientation = data.orientation
    form.value.decoration = data.decoration
    form.value.house_type = data.house_type
    form.value.cron = data.cron
  } catch (e) {
    console.error('Failed to generate task', e)
  } finally {
    generating.value = false
  }
}

function resetForm() {
  form.value = {
    task_name: '', keyword: '', city_code: 'bj', house_type: 'ershoufang',
    min_price: null, max_price: null, min_area: null, max_area: null,
    rooms: '', floor_type: '', orientation: '', decoration: '',
    cron: '0 */2 * * *', max_pages: 5, analyze_images: true,
    decision_mode: 'ai', enabled: true,
  }
  aiDescription.value = ''
}

onMounted(loadTasks)
</script>
