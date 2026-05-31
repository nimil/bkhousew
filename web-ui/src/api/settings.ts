import api from './client'
import type { NotificationChannel } from '@/types'

export interface CookieItem {
  name: string
  value: string
  domain: string
  path: string
}

export const settingsApi = {
  getAll: () => api.get<Record<string, string>>('/api/settings'),
  update: (key: string, value: string) => api.put('/api/settings', { key, value }),
  delete: (key: string) => api.delete(`/api/settings/${key}`),
  login: (username: string, password: string) =>
    api.post<{ access_token: string; token_type: string }>('/api/settings/login', { username, password }),
  notificationChannels: () => api.get<NotificationChannel[]>('/api/settings/notification-channels'),
  testChannel: (name: string) => api.post(`/api/settings/notification-channels/${name}/test`),
  getBeikeCookies: () => api.get<{ cookies: CookieItem[]; configured: boolean }>('/api/settings/beike-cookies'),
  updateBeikeCookies: (cookies: CookieItem[]) => api.put('/api/settings/beike-cookies', { cookies }),
  deleteBeikeCookies: () => api.delete('/api/settings/beike-cookies'),
}

export const promptsApi = {
  list: () => api.get('/api/prompts'),
  get: (name: string) => api.get(`/api/prompts/${name}`),
  create: (name: string, content: string) => api.post('/api/prompts', { name, content }),
  update: (name: string, content: string) => api.put(`/api/prompts/${name}`, { content }),
  delete: (name: string) => api.delete(`/api/prompts/${name}`),
}
