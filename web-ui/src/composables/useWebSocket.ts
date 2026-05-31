import { ref, onUnmounted } from 'vue'

export function useWebSocket() {
  const ws = ref<WebSocket | null>(null)
  const connected = ref(false)
  const lastEvent = ref<any>(null)
  let shouldReconnect = false
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null

  function connect() {
    disconnect()
    shouldReconnect = true

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws`
    ws.value = new WebSocket(wsUrl)

    ws.value.onopen = () => {
      connected.value = true
    }

    ws.value.onclose = () => {
      connected.value = false
      // 仅在非主动断开时自动重连
      if (shouldReconnect) {
        reconnectTimer = setTimeout(connect, 5000)
      }
    }

    ws.value.onerror = () => {
      // onclose 会在 onerror 之后触发，重连逻辑在 onclose 中处理
    }

    ws.value.onmessage = (event) => {
      try {
        lastEvent.value = JSON.parse(event.data)
      } catch {
        // ignore
      }
    }
  }

  function disconnect() {
    shouldReconnect = false
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
  }

  onUnmounted(() => {
    disconnect()
  })

  return {
    connected,
    lastEvent,
    connect,
    disconnect,
  }
}
