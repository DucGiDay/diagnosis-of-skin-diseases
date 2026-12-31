<script setup>
import { useRoute } from 'vue-router'
import { api } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import LoadStatus from '../components/LoadStatus.vue'
import { useLoad } from '../load.js'
import { formatDay } from '../text.js'

const id = useRoute().params.id
const { data: article, loading, error, load } = useLoad(() => api.get(`/articles/${id}`))

// Các đoạn cách nhau một dòng trống.
const splitBlocks = (content) => content.trim().split(/\n\s*\n/)

// Bài viết là chữ thường, nên coi đoạn chỉ có một dòng và không có dấu câu ở cuối là tiêu đề nhỏ.
const isHeading = (block) => /^[^-].*[^.,:;!]$/.test(block)
</script>

<template>
  <div class="narrow">
    <RouterLink class="text-link" to="/articles"><AppIcon name="back" />Kiến thức</RouterLink>
    <LoadStatus :loading="loading" :error="error" @retry="load" />
    <article v-if="article">
      <h1>{{ article.title }}</h1>
      <p class="date">Cập nhật {{ formatDay(article.updated_at) }}</p>
      <div class="content">
        <template v-for="(block, index) in splitBlocks(article.content)" :key="index">
          <h2 v-if="isHeading(block)">{{ block }}</h2>
          <!-- multiline giữ các chỗ xuống dòng mà admin đã gõ -->
          <p v-else class="multiline">{{ block }}</p>
        </template>
      </div>
      <div class="panel">
        <h2>Nguồn tham khảo</h2>
        <p class="multiline">{{ article.source }}</p>
      </div>
    </article>
  </div>
</template>

<style scoped>
article { margin-top: 8px; }
.date { margin-top: 6px; font-size: 15px; }
.content { margin-block: 24px 32px; font-size: 17px; line-height: 1.7; }
.content p { margin-bottom: 16px; color: var(--ink); }
.content h2 { margin: 32px 0 8px; font-size: 20px; }
.panel h2 { margin-bottom: 6px; font-size: 17px; }
</style>
