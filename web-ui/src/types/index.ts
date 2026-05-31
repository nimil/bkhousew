/** 全局类型定义 */

export interface Task {
  id: number
  task_name: string
  keyword: string
  description: string
  enabled: boolean
  is_running: boolean
  city_code: string
  district_code: string
  min_price: number | null
  max_price: number | null
  min_area: number | null
  max_area: number | null
  rooms: string
  floor_type: string
  orientation: string
  decoration: string
  house_type: string
  max_pages: number
  analyze_images: boolean
  cron: string
  decision_mode: string
  keyword_rules: string
  ai_prompt_base_file: string
  ai_prompt_criteria_file: string
  created_at: string | null
  updated_at: string | null
  last_run_at: string | null
  next_run_at: string | null
}

export interface HouseResult {
  id: number
  task_id: number
  keyword: string
  task_name: string
  crawl_time: string | null
  title: string
  link: string
  link_unique_key: string
  price: number | null
  price_display: string
  unit_price: number | null
  unit_price_display: string
  area: number | null
  rooms: string
  floor: string
  orientation: string
  decoration: string
  house_type: string
  building_age: string
  community: string
  address: string
  district: string
  is_recommended: boolean
  analysis_source: string
  keyword_hit_count: number
  ai_summary: string
  status: string
  image_url: string
}

export interface TaskLog {
  id: number
  task_name: string
  run_id: string
  level: string
  message: string
  created_at: string | null
}

export interface DashboardStats {
  total_tasks: number
  enabled_tasks: number
  running_tasks: number
  total_results: number
  today_results: number
  recommended_results: number
  price_down_count: number
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  limit: number
  offset: number
}

export interface NotificationChannel {
  name: string
  configured: boolean
}

export const HOUSE_TYPE_OPTIONS = [
  { value: 'ershoufang', label: '二手房' },
  { value: 'xinfang', label: '新房' },
  { value: 'zufang', label: '租房' },
]

export const CITY_OPTIONS = [
  { value: 'bj', label: '北京' },
  { value: 'sh', label: '上海' },
  { value: 'gz', label: '广州' },
  { value: 'sz', label: '深圳' },
  { value: 'cd', label: '成都' },
  { value: 'hz', label: '杭州' },
  { value: 'wuhan', label: '武汉' },
  { value: 'nanjing', label: '南京' },
  { value: 'tianjin', label: '天津' },
  { value: 'chongqing', label: '重庆' },
  { value: 'suzhou', label: '苏州' },
  { value: 'xiamen', label: '厦门' },
  { value: 'changsha', label: '长沙' },
  { value: 'zhengzhou', label: '郑州' },
  { value: 'dalian', label: '大连' },
  { value: 'shenyang', label: '沈阳' },
  { value: 'qingdao', label: '青岛' },
  { value: 'xian', label: '西安' },
  { value: 'kunming', label: '昆明' },
  { value: 'hefei', label: '合肥' },
  { value: 'jinan', label: '济南' },
  { value: 'foshan', label: '佛山' },
  { value: 'dongguan', label: '东莞' },
  { value: 'shijiazhuang', label: '石家庄' },
  { value: 'fuzhou', label: '福州' },
  { value: 'nanning', label: '南宁' },
]

export const FLOOR_TYPE_OPTIONS = [
  { value: '', label: '不限' },
  { value: '低', label: '低楼层' },
  { value: '中', label: '中楼层' },
  { value: '高', label: '高楼层' },
]

export const ORIENTATION_OPTIONS = [
  { value: '', label: '不限' },
  { value: '南', label: '朝南' },
  { value: '南北', label: '南北通透' },
  { value: '东', label: '朝东' },
  { value: '西', label: '朝西' },
  { value: '北', label: '朝北' },
]

export const DECORATION_OPTIONS = [
  { value: '', label: '不限' },
  { value: '毛坯', label: '毛坯' },
  { value: '简装', label: '简装' },
  { value: '精装', label: '精装' },
  { value: '豪装', label: '豪装' },
]
