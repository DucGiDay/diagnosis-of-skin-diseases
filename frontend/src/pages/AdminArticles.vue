<script setup>
import { ref } from 'vue'
import { api } from '../api.js'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import LoadStatus from '../components/LoadStatus.vue'
import ScenePanel from '../components/ScenePanel.vue'
import { useLoad } from '../load.js'
import { formatDay } from '../text.js'

const { data: articles, loading, error, load } = useLoad(() => api.get('/articles'))
const actionError = ref('')

const removeDialog = ref(null)
const chosen = ref(null) // bài đang hỏi có xóa không

function askRemove(article) {
  chosen.value = article
  removeDialog.value.open()
}

async function remove(article) {
  actionError.value = ''
  try {
    await api.delete(`/articles/${article.id}`)
    articles.value = articles.value.filter((a) => a.id !== article.id)
  } catch (e) {
    actionError.value = e.message
  }
}
</script>

<template>
  <div class="heading">
    <h1>Bài kiến thức</h1>
    <RouterLink v-if="articles?.length" class="button" to="/admin/articles/new">Thêm bài</RouterLink>
  </div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <p v-if="actionError" role="alert">{{ actionError }}</p>

  <ScenePanel v-if="articles && !articles.length">
    <h2>Chưa có bài viết</h2>
    <p>Bài bạn thêm sẽ hiện ở mục Kiến thức cho mọi người đọc.</p>
    <RouterLink class="button" to="/admin/articles/new">Thêm bài</RouterLink>
  </ScenePanel>
  <ul v-else-if="articles" class="rows">
    <li v-for="article in articles" :key="article.id">
      <div class="title">
        <strong>{{ article.title }}</strong>
        <small>Cập nhật {{ formatDay(article.updated_at) }}</small>
      </div>
      <RouterLink class="text-link" :to="`/admin/articles/${article.id}`">Sửa</RouterLink>
      <button class="text-link danger" type="button" @click="askRemove(article)">Xóa</button>
    </li>
  </ul>

  <ConfirmDialog ref="removeDialog" title="Xóa bài này?" button="Xóa bài" @confirm="remove(chosen)">
    Bài "{{ chosen?.title }}" sẽ bị xóa và không khôi phục được.
  </ConfirmDialog>
</template>

<style scoped>
.title { flex: 1; min-width: 0; }
</style>
