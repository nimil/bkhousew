import api from './client'
import type { DashboardStats } from '@/types'

export const dashboardApi = {
  stats: () => api.get<DashboardStats>('/api/dashboard/stats'),
  recentRecommended: (limit = 10) => api.get('/api/dashboard/recent-recommended', { params: { limit } }),
}
