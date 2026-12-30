<script setup>
import { computed, ref } from 'vue'
import { api } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import LoadStatus from '../components/LoadStatus.vue'
import ScenePanel from '../components/ScenePanel.vue'
import { useLoad } from '../load.js'
import { formatDate, resultTitle } from '../text.js'

const { data: results, loading, error, load } = useLoad(() => api.get('/predictions'))
const chosenLabel = ref('')

// Chỉ cho lọc theo những dấu hiệu đang có trong lịch sử: [['nevus', 'Nốt ruồi'], ...]
const labels = computed(() => [...new Map(results.value.map((r) => [r.label, r.name]))])
const shown = computed(() =>
  results.value.filter((r) => !chosenLabel.value || r.label === chosenLabel.value),
)
</script>

<template>
  <div class="heading">
    <h1>Lịch sử</h1>
    <label v-if="results?.length" class="filter">
      Lọc theo dấu hiệu
      <select v-model="chosenLabel">
        <option value="">Tất cả</option>
        <option v-for="[label, name] in labels" :key="label" :value="label">{{ name }}</option>
      </select>
    </label>
  </div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />

  <ScenePanel v-if="results && !results.length">
    <h2>Chưa có kết quả nào</h2>
    <p>Mỗi lần kiểm tra ảnh, kết quả được tự động lưu ở đây.</p>
    <RouterLink class="button" to="/image-check"><AppIcon name="scan" />Kiểm tra ảnh</RouterLink>
  </ScenePanel>

  <ul v-else-if="results" class="rows">
    <li v-for="result in shown" :key="result.id">
      <RouterLink :to="`/results/${result.id}`">
        <img class="photo" :src="result.image_url" alt="" width="76" height="76" loading="lazy" />
        <span>
          <strong>{{ resultTitle(result) }}</strong>
          <small>{{ formatDate(result.created_at) }}</small>
          <small v-if="result.lesion_name" class="spot"><AppIcon name="folder" />{{ result.lesion_name }}</small>
        </span>
        <AppIcon name="next" />
      </RouterLink>
    </li>
  </ul>
</template>

<style scoped>
.filter { display: flex; align-items: center; gap: 12px; font-size: 15px; white-space: nowrap; }
.filter select { min-height: 44px; margin: 0; }
.rows > li { padding: 0; }
.rows a { display: flex; flex: 1; align-items: center; gap: 16px; min-width: 0; padding: 14px 0; }
.rows span { flex: 1; min-width: 0; }
.rows small { display: block; }
.spot { display: flex !important; align-items: center; gap: 6px; }
.spot .icon { width: 15px; height: 15px; }
.rows a > .icon { color: var(--muted); }
@media (max-width: 700px) {
  .filter { flex: 1 1 100%; }
}
</style>
