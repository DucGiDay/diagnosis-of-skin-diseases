import { ref } from 'vue'

// Dùng chung cho các trang cần tải dữ liệu: giữ dữ liệu, trạng thái đang tải và lỗi.
export function useLoad(getData) {
  const data = ref(null)
  const loading = ref(false)
  const error = ref('')

  async function load() {
    loading.value = true
    error.value = ''
    try {
      data.value = await getData()
    } catch (e) {
      error.value = e.message
    }
    loading.value = false
  }

  load()
  return { data, loading, error, load }
}
