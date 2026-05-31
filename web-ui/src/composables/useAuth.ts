import { ref, computed } from 'vue'
import { settingsApi } from '@/api/settings'

const token = ref(localStorage.getItem('token') || '')
const isAuthenticated = computed(() => !!token.value)

export function useAuth() {
  async function login(username: string, password: string) {
    const res = await settingsApi.login(username, password)
    token.value = res.data.access_token
    localStorage.setItem('token', res.data.access_token)
  }

  function logout() {
    token.value = ''
    localStorage.removeItem('token')
    window.location.href = '/login'
  }

  return {
    token,
    isAuthenticated,
    login,
    logout,
  }
}
