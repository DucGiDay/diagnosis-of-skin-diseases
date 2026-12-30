<script setup>
import { api } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import LoadStatus from '../components/LoadStatus.vue'
import ScenePanel from '../components/ScenePanel.vue'
import { useLoad } from '../load.js'
import { formatDay } from '../text.js'

const { data: articles, loading, error, load } = useLoad(() => api.get('/articles'))
</script>

<template>
  <div class="heading"><h1>Kiến thức</h1></div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <ScenePanel v-if="articles && !articles.length">
    <h2>Chưa có bài viết</h2>
    <p>Các bài kiến thức về da sẽ được đăng ở đây.</p>
  </ScenePanel>
  <ul v-else-if="articles" class="rows">
    <li v-for="article in articles" :key="article.id">
      <RouterLink :to="`/articles/${article.id}`">
        <span>
          <strong>{{ article.title }}</strong>
          <small>Cập nhật {{ formatDay(article.updated_at) }}</small>
        </span>
        <AppIcon name="next" />
      </RouterLink>
    </li>
  </ul>
</template>

<style scoped>
.rows > li { padding: 0; }
.rows a { display: flex; flex: 1; align-items: center; gap: 16px; min-width: 0; padding: 18px 0; }
.rows span { flex: 1; min-width: 0; }
.rows strong { font-size: 18px; }
.rows .icon { color: var(--muted); }
</style>
