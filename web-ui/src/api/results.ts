import api from './client'
import type { HouseResult, PaginatedResponse } from '@/types'

export interface ResultQuery {
  task_id?: number
  task_name?: string
  keyword?: string
  is_recommended?: boolean
  house_type?: string
  min_price?: number
  max_price?: number
  limit?: number
  offset?: number
}

export const resultsApi = {
  list: (params: ResultQuery) => api.get<PaginatedResponse<HouseResult>>('/api/results', { params }),
  get: (id: number) => api.get<HouseResult>(`/api/results/${id}`),
  delete: (id: number) => api.delete(`/api/results/${id}`),
  blacklist: (id: number) => api.post(`/api/results/${id}/blacklist`),
  unblacklist: (id: number) => api.post(`/api/results/${id}/unblacklist`),
  exportCsv: (params?: Partial<ResultQuery>) => api.get('/api/results/export/csv', {
    params,
    responseType: 'blob',
  }),
  priceHistory: (houseId: string, days = 30) => api.get(`/api/results/price-history/${houseId}`, { params: { days } }),
  communityTrend: (community: string, district = '', days = 30) =>
    api.get('/api/results/community-trend', { params: { community, district, days } }),
}
