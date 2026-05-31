import api from './client'
import type { Task } from '@/types'

export interface TaskCreateData {
  task_name: string
  keyword?: string
  description?: string
  enabled?: boolean
  city_code?: string
  district_code?: string
  min_price?: number | null
  max_price?: number | null
  min_area?: number | null
  max_area?: number | null
  rooms?: string
  floor_type?: string
  orientation?: string
  decoration?: string
  house_type?: string
  max_pages?: number
  analyze_images?: boolean
  cron?: string
  decision_mode?: string
  keyword_rules?: string
}

export const tasksApi = {
  list: () => api.get<Task[]>('/api/tasks'),
  get: (id: number) => api.get<Task>(`/api/tasks/${id}`),
  create: (data: TaskCreateData) => api.post<Task>('/api/tasks', data),
  update: (id: number, data: Partial<TaskCreateData>) => api.put<Task>(`/api/tasks/${id}`, data),
  delete: (id: number) => api.delete(`/api/tasks/${id}`),
  toggle: (id: number) => api.post(`/api/tasks/${id}/toggle`),
  run: (id: number) => api.post(`/api/tasks/${id}/run`),
  generate: (description: string) => api.post('/api/tasks/generate', { description }),
}
