<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api.js'
import AppDialog from '../components/AppDialog.vue'
import LoadStatus from '../components/LoadStatus.vue'
import ScenePanel from '../components/ScenePanel.vue'
import SkinSpotForm from '../components/SkinSpotForm.vue'
import { useLoad } from '../load.js'
import { formatDay } from '../text.js'

const router = useRouter()
const { data: spots, loading, error, load } = useLoad(() => api.get('/lesions'))
const createDialog = ref(null)
const saveError = ref('')

async function create(newSpot) {
  saveError.value = ''
  try {
    const spot = await api.post('/lesions', newSpot)
    router.push(`/skin-spots/${spot.id}`)
  } catch (e) {
    saveError.value = e.message
  }
}
</script>

<template>
  <div class="heading">
    <h1>Vết da của tôi</h1>
    <button v-if="spots?.length" class="button" type="button" @click="createDialog.open()">Tạo vết da</button>
  </div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />

  <ScenePanel v-if="spots && !spots.length">
    <h2>Chưa có vết da nào</h2>
    <p>Gom ảnh của cùng một vết da vào một chỗ để xem lại và so sánh theo ngày.</p>
    <button class="button" type="button" @click="createDialog.open()">Tạo vết da</button>
  </ScenePanel>

  <ul v-else-if="spots" class="spots">
    <li v-for="spot in spots" :key="spot.id">
      <RouterLink :to="`/skin-spots/${spot.id}`">
        <img v-if="spot.image_url" class="photo" :src="spot.image_url" alt="" width="360" height="270" loading="lazy" />
        <span v-else class="photo empty">Chưa có ảnh</span>
        <h2>{{ spot.name }}</h2>
        <p>{{ spot.body_part }}, {{ spot.image_count }} ảnh</p>
        <p v-if="spot.latest_at">Ảnh gần nhất: {{ formatDay(spot.latest_at) }}</p>
      </RouterLink>
    </li>
  </ul>

  <AppDialog ref="createDialog" title="Tạo vết da mới">
    <SkinSpotForm :error="saveError" @save="create" />
  </AppDialog>
</template>

<style scoped>
.spots { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 260px), 1fr)); gap: 32px 24px; }
.spots .photo { width: 100%; height: auto; aspect-ratio: 4 / 3; border-radius: 18px; }
.spots .empty { display: grid; place-items: center; color: var(--muted); }
.spots h2 { margin-top: 12px; font-size: 18px; overflow-wrap: anywhere; }
.spots a:hover h2 { color: var(--blue); }
.spots p { font-size: 15px; }
</style>
