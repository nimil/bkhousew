import api from './client'
import type { TaskLog } from '@/types'

export const logsApi = {
  list: (params?: { task_name?: string; level?: string; limit?: number; offset?: number }) =>
    api.get<{ items: TaskLog[]; limit: number; offset: number }>('/api/logs', { params }),
  cleanup: () => api.post('/api/logs/cleanup'),
}
