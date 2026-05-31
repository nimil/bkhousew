import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatPrice(price: number | null): string {
  if (price === null || price === undefined) return '-'
  if (price >= 10000) return `${(price / 10000).toFixed(1)}亿`
  return `${price.toFixed(0)}万`
}

export function formatArea(area: number | null): string {
  if (area === null || area === undefined) return '-'
  return `${area.toFixed(1)}㎡`
}

export function formatTime(time: string | null): string {
  if (!time) return '-'
  const d = new Date(time)
  return d.toLocaleString('zh-CN')
}

export function houseTypeLabel(type: string): string {
  const map: Record<string, string> = {
    ershoufang: '二手房',
    xinfang: '新房',
    zufang: '租房',
  }
  return map[type] || type
}
