<template>
  <div class="space-y-6">
    <h2 class="text-xl font-bold text-gray-900">系统设置</h2>

    <!-- 标签页 -->
    <div class="flex space-x-1 bg-gray-100 p-1 rounded-lg w-fit">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        @click="activeTab = tab.key"
        class="px-4 py-2 rounded-md text-sm font-medium transition-colors"
        :class="activeTab === tab.key ? 'bg-white shadow text-gray-900' : 'text-gray-500 hover:text-gray-700'"
      >{{ tab.label }}</button>
    </div>

    <!-- 贝壳 Cookie 配置 -->
    <div v-if="activeTab === 'cookie'" class="card p-6 space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h3 class="font-medium text-gray-900">贝壳网站 Cookie</h3>
          <p class="text-sm text-gray-500 mt-1">配置贝壳网站登录后的 Cookie，爬虫将使用这些 Cookie 访问页面</p>
        </div>
        <div class="flex items-center space-x-2">
          <span class="text-xs px-2 py-1 rounded" :class="cookieConfigured ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'">
            {{ cookieConfigured ? '已配置' : '未配置' }}
          </span>
        </div>
      </div>

      <!-- 快速导入 -->
      <div class="p-4 bg-blue-50 rounded-lg space-y-3">
        <h4 class="text-sm font-medium text-blue-900">快速导入 Cookie</h4>
        <p class="text-xs text-blue-700">
          1. 用浏览器登录 <a href="https://jn.ke.com" target="_blank" class="underline">贝壳网站</a>（选你的城市）<br>
          2. 按 F12 打开开发者工具 → Application → Cookies<br>
          3. 复制以下关键 Cookie 的值，粘贴到下方输入框：<br>
          &nbsp;&nbsp;&nbsp;· <code>lianjia_uuid</code> — 用户唯一标识<br>
          &nbsp;&nbsp;&nbsp;· <code>lianjia_ssid</code> — 会话 ID<br>
          &nbsp;&nbsp;&nbsp;· <code>lianjia_token</code> — 登录令牌（最重要）<br>
          &nbsp;&nbsp;&nbsp;· <code>lianjia_web_sid</code> — Web 会话（如有）
        </p>
        <div class="space-y-2">
          <div>
            <label class="block text-xs font-medium text-blue-800 mb-1">lianjia_token <span class="text-red-500">*必填</span></label>
            <input v-model="cookieInputs.lianjia_token" type="text" placeholder="从浏览器 Cookie 中复制粘贴" class="input text-xs" />
          </div>
          <div>
            <label class="block text-xs font-medium text-blue-800 mb-1">lianjia_uuid</label>
            <input v-model="cookieInputs.lianjia_uuid" type="text" placeholder="从浏览器 Cookie 中复制粘贴" class="input text-xs" />
          </div>
          <div>
            <label class="block text-xs font-medium text-blue-800 mb-1">lianjia_ssid</label>
            <input v-model="cookieInputs.lianjia_ssid" type="text" placeholder="从浏览器 Cookie 中复制粘贴" class="input text-xs" />
          </div>
          <div>
            <label class="block text-xs font-medium text-blue-800 mb-1">lianjia_web_sid</label>
            <input v-model="cookieInputs.lianjia_web_sid" type="text" placeholder="从浏览器 Cookie 中复制粘贴" class="input text-xs" />
          </div>
        </div>
        <button @click="saveQuickCookies" class="btn-primary text-xs" :disabled="!cookieInputs.lianjia_token">
          保存 Cookie
        </button>
      </div>

      <!-- 高级：原始 Cookie 文本导入 -->
      <div class="p-4 bg-gray-50 rounded-lg space-y-3">
        <h4 class="text-sm font-medium text-gray-700">高级：批量导入</h4>
        <p class="text-xs text-gray-500">
          从浏览器 F12 → Network → 任意请求 → Request Headers → Cookie 字段，复制完整内容粘贴到下方
        </p>
        <textarea
          v-model="rawCookieText"
          class="input text-xs font-mono h-20"
          placeholder="lianjia_uuid=xxx; lianjia_ssid=xxx; lianjia_token=xxx; ..."
        ></textarea>
        <button @click="parseRawCookies" class="btn-secondary text-xs">
          解析并保存
        </button>
      </div>

      <!-- 已配置的 Cookie 列表 -->
      <div v-if="cookieConfigured && savedCookies.length > 0" class="space-y-2">
        <div class="flex items-center justify-between">
          <h4 class="text-sm font-medium text-gray-700">已保存的 Cookie ({{ savedCookies.length }})</h4>
          <button @click="deleteCookies" class="text-xs text-red-500 hover:text-red-700">清除全部</button>
        </div>
        <div v-for="c in savedCookies" :key="c.name" class="flex items-center justify-between p-2 bg-gray-50 rounded text-xs">
          <span class="font-mono text-gray-700">{{ c.name }}</span>
          <span class="text-gray-400 truncate max-w-[200px]">{{ c.value.substring(0, 20) }}{{ c.value.length > 20 ? '...' : '' }}</span>
        </div>
      </div>

      <div v-if="cookieSaveMsg" class="text-sm" :class="cookieSaveSuccess ? 'text-green-600' : 'text-red-600'">
        {{ cookieSaveMsg }}
      </div>
    </div>

    <!-- AI 配置 -->
    <div v-if="activeTab === 'ai'" class="card p-6 space-y-4">
      <h3 class="font-medium text-gray-900">AI 模型配置</h3>
      <p class="text-sm text-gray-500">AI 配置通过环境变量 (.env 文件) 管理，修改后需重启服务生效。</p>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">API Base URL</label>
          <p class="text-sm text-gray-600">AI_BASE_URL</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">API Key</label>
          <p class="text-sm text-gray-600">AI_API_KEY</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">模型名称</label>
          <p class="text-sm text-gray-600">AI_MODEL</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Max Tokens</label>
          <p class="text-sm text-gray-600">AI_MAX_TOKENS</p>
        </div>
      </div>
    </div>

    <!-- 通知配置 -->
    <div v-if="activeTab === 'notification'" class="card p-6 space-y-4">
      <h3 class="font-medium text-gray-900">通知渠道配置</h3>
      <p class="text-sm text-gray-500">通知配置通过环境变量 (.env 文件) 管理。</p>
      <div class="space-y-3">
        <div
          v-for="channel in channels"
          :key="channel.name"
          class="flex items-center justify-between p-3 rounded-lg border"
          :class="channel.configured ? 'border-green-200 bg-green-50' : 'border-gray-200 bg-gray-50'"
        >
          <div>
            <p class="font-medium text-gray-900">{{ channel.name }}</p>
            <p class="text-xs" :class="channel.configured ? 'text-green-600' : 'text-gray-400'">
              {{ channel.configured ? '已配置' : '未配置' }}
            </p>
          </div>
          <button
            v-if="channel.configured"
            @click="testChannel(channel.name)"
            class="btn-secondary text-xs"
          >测试</button>
        </div>
      </div>
    </div>

    <!-- Prompt 编辑 -->
    <div v-if="activeTab === 'prompts'" class="card p-6 space-y-4">
      <h3 class="font-medium text-gray-900">Prompt 模板管理</h3>
      <div class="space-y-3">
        <div
          v-for="prompt in prompts"
          :key="prompt.name"
          class="flex items-center justify-between p-3 rounded-lg border border-gray-200"
        >
          <div>
            <p class="font-medium text-gray-900">{{ prompt.name }}</p>
            <p class="text-xs text-gray-400">{{ prompt.is_default ? '默认模板' : '自定义' }}</p>
          </div>
          <button @click="editPrompt(prompt.name)" class="btn-secondary text-xs">编辑</button>
        </div>
      </div>

      <!-- Prompt 编辑器 -->
      <div v-if="editingPrompt" class="mt-4">
        <div class="flex items-center justify-between mb-2">
          <h4 class="font-medium text-gray-900">{{ editingPrompt.name }}</h4>
          <div class="flex space-x-2">
            <button @click="cancelEditPrompt" class="btn-secondary text-xs">取消</button>
            <button @click="savePrompt" class="btn-primary text-xs">保存</button>
          </div>
        </div>
        <textarea
          v-model="editingPrompt.content"
          class="input font-mono text-xs h-64"
        ></textarea>
      </div>
    </div>

    <!-- 代理配置 -->
    <div v-if="activeTab === 'proxy'" class="card p-6 space-y-4">
      <h3 class="font-medium text-gray-900">代理与爬虫配置</h3>
      <p class="text-sm text-gray-500">代理和爬虫配置通过环境变量 (.env 文件) 管理，修改后需重启服务生效。</p>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">代理 URL</label>
          <p class="text-sm text-gray-600">SCRAPER_PROXY_URL</p>
          <p class="text-xs text-gray-400">支持多个代理，逗号分隔</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">请求间隔(秒)</label>
          <p class="text-sm text-gray-600">SCRAPER_REQUEST_INTERVAL</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">无头模式</label>
          <p class="text-sm text-gray-600">SCRAPER_HEADLESS</p>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">最大页数</label>
          <p class="text-sm text-gray-600">SCRAPER_MAX_PAGES</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { settingsApi, promptsApi } from '@/api/settings'
import type { NotificationChannel } from '@/types'

const activeTab = ref('cookie')
const tabs = [
  { key: 'cookie', label: '贝壳 Cookie' },
  { key: 'ai', label: 'AI 配置' },
  { key: 'notification', label: '通知配置' },
  { key: 'prompts', label: 'Prompt 编辑' },
  { key: 'proxy', label: '代理配置' },
]

const channels = ref<NotificationChannel[]>([])
const prompts = ref<any[]>([])
const editingPrompt = ref<{ name: string; content: string } | null>(null)

// Cookie 配置相关
const cookieConfigured = ref(false)
const savedCookies = ref<{ name: string; value: string; domain: string; path: string }[]>([])
const cookieInputs = ref({
  lianjia_token: '',
  lianjia_uuid: '',
  lianjia_ssid: '',
  lianjia_web_sid: '',
})
const rawCookieText = ref('')
const cookieSaveMsg = ref('')
const cookieSaveSuccess = ref(false)

async function loadCookies() {
  try {
    const res = await settingsApi.getBeikeCookies()
    cookieConfigured.value = res.data.configured
    savedCookies.value = res.data.cookies || []
    // 回填输入框
    for (const c of savedCookies.value) {
      if (c.name in cookieInputs.value) {
        (cookieInputs.value as any)[c.name] = c.value
      }
    }
  } catch (e) {
    console.error('Failed to load cookies', e)
  }
}

async function saveQuickCookies() {
  const cookies: { name: string; value: string; domain: string; path: string }[] = []
  for (const [name, value] of Object.entries(cookieInputs.value)) {
    if (value.trim()) {
      cookies.push({ name, value: value.trim(), domain: '.ke.com', path: '/' })
    }
  }
  if (cookies.length === 0) {
    cookieSaveMsg.value = '至少需要填写一个 Cookie'
    cookieSaveSuccess.value = false
    return
  }
  try {
    await settingsApi.updateBeikeCookies(cookies)
    cookieSaveMsg.value = '保存成功！'
    cookieSaveSuccess.value = true
    await loadCookies()
  } catch (e) {
    cookieSaveMsg.value = '保存失败'
    cookieSaveSuccess.value = false
  }
  setTimeout(() => { cookieSaveMsg.value = '' }, 3000)
}

async function parseRawCookies() {
  const raw = rawCookieText.value.trim()
  if (!raw) return
  const cookies: { name: string; value: string; domain: string; path: string }[] = []
  const pairs = raw.split(';')
  for (const pair of pairs) {
    const eqIdx = pair.indexOf('=')
    if (eqIdx === -1) continue
    const name = pair.substring(0, eqIdx).trim()
    const value = pair.substring(eqIdx + 1).trim()
    if (name && value) {
      cookies.push({ name, value, domain: '.ke.com', path: '/' })
    }
  }
  if (cookies.length === 0) {
    cookieSaveMsg.value = '未解析到有效 Cookie'
    cookieSaveSuccess.value = false
    return
  }
  try {
    await settingsApi.updateBeikeCookies(cookies)
    cookieSaveMsg.value = `解析并保存了 ${cookies.length} 个 Cookie！`
    cookieSaveSuccess.value = true
    rawCookieText.value = ''
    await loadCookies()
  } catch (e) {
    cookieSaveMsg.value = '保存失败'
    cookieSaveSuccess.value = false
  }
  setTimeout(() => { cookieSaveMsg.value = '' }, 3000)
}

async function deleteCookies() {
  try {
    await settingsApi.deleteBeikeCookies()
    cookieConfigured.value = false
    savedCookies.value = []
    cookieInputs.value = { lianjia_token: '', lianjia_uuid: '', lianjia_ssid: '', lianjia_web_sid: '' }
  } catch (e) {
    console.error('Failed to delete cookies', e)
  }
}

async function loadChannels() {
  try {
    const res = await settingsApi.notificationChannels()
    channels.value = res.data
  } catch (e) {
    console.error('Failed to load channels', e)
  }
}

async function testChannel(name: string) {
  try {
    const res = await settingsApi.testChannel(name)
    alert(res.data.success ? '测试成功！' : `测试失败: ${res.data.message}`)
  } catch (e) {
    alert('测试失败')
  }
}

async function loadPrompts() {
  try {
    const res = await promptsApi.list()
    prompts.value = res.data
  } catch (e) {
    console.error('Failed to load prompts', e)
  }
}

async function editPrompt(name: string) {
  try {
    const res = await promptsApi.get(name)
    editingPrompt.value = { name, content: res.data.content }
  } catch (e) {
    console.error('Failed to load prompt', e)
  }
}

function cancelEditPrompt() {
  editingPrompt.value = null
}

async function savePrompt() {
  if (!editingPrompt.value) return
  try {
    await promptsApi.update(editingPrompt.value.name, editingPrompt.value.content)
    editingPrompt.value = null
    await loadPrompts()
  } catch (e) {
    console.error('Failed to save prompt', e)
  }
}

onMounted(() => {
  loadCookies()
  loadChannels()
  loadPrompts()
})
</script>
