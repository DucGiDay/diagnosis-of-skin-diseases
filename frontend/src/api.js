import { ref } from 'vue'

// Người đang đăng nhập: { username, role }. Bằng null nếu là khách.
export const user = ref(null)

async function request(method, url, body) {
  const options = { method }
  if (body instanceof FormData) {
    options.body = body
  } else if (body) {
    options.headers = { 'Content-Type': 'application/json' }
    options.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch('/api' + url, options)
  } catch {
    throw new Error('Không kết nối được tới máy chủ. Hãy kiểm tra mạng và thử lại.')
  }

  // Đang dùng mà hết phiên thì đưa về trang đăng nhập, xong sẽ quay lại trang cũ.
  if (response.status === 401 && user.value) {
    user.value = null
    const next = encodeURIComponent(location.hash.slice(1))
    location.hash = `#/login?expired=1&next=${next}`
  }

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const message = typeof data?.detail === 'string' ? data.detail : null
    throw new Error(message || 'Máy chủ đang gặp lỗi. Hãy thử lại.')
  }
  return data
}

export const api = {
  get: (url) => request('GET', url),
  post: (url, body) => request('POST', url, body),
  put: (url, body) => request('PUT', url, body),
  delete: (url) => request('DELETE', url),
}

export async function loadUser() {
  user.value = await api.get('/me').catch(() => null)
}
