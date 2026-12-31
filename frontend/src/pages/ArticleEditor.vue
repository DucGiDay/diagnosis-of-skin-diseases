<script setup>
// Dùng cho cả thêm bài (không có id) và sửa bài.
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import LoadStatus from '../components/LoadStatus.vue'
import { useLoad } from '../load.js'

const router = useRouter()
const id = useRoute().params.id
const { data: article, loading, error, load } = useLoad(async () =>
  id ? api.get(`/articles/${id}`) : { title: '', content: '', source: '' },
)
const saving = ref(false)
const saveError = ref('')

async function save() {
  saving.value = true
  saveError.value = ''
  try {
    if (id) await api.put(`/articles/${id}`, article.value)
    else await api.post('/articles', article.value)
    router.push('/admin/articles')
  } catch (e) {
    saveError.value = e.message
  }
  saving.value = false
}
</script>

<template>
  <div class="narrow">
    <RouterLink class="text-link" to="/admin/articles"><AppIcon name="back" />Bài kiến thức</RouterLink>
    <div class="heading"><h1>{{ id ? 'Sửa bài kiến thức' : 'Thêm bài kiến thức' }}</h1></div>
    <LoadStatus :loading="loading" :error="error" @retry="load" />
    <form v-if="article" class="form" @submit.prevent="save">
      <label>Tiêu đề <input v-model="article.title" required /></label>
      <label>
        Nội dung <textarea v-model="article.content" required rows="12"></textarea>
        <small class="hint">Để một dòng trống giữa các đoạn. Tiêu đề nhỏ viết riêng một dòng, không có dấu chấm ở cuối.</small>
      </label>
      <label>Nguồn tham khảo <textarea v-model="article.source" required rows="3"></textarea></label>
      <p v-if="saveError" role="alert">{{ saveError }}</p>
      <div class="actions">
        <button class="button" :disabled="saving">{{ saving ? 'Đang lưu…' : 'Lưu bài' }}</button>
        <RouterLink class="button secondary" to="/admin/articles">Hủy</RouterLink>
      </div>
    </form>
  </div>
</template>

<style scoped>
.heading { margin-top: 8px; }
</style>
