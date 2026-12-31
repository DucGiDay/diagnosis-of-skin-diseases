<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import AppDialog from '../components/AppDialog.vue'
import AppIcon from '../components/AppIcon.vue'
import BarList from '../components/BarList.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import LoadStatus from '../components/LoadStatus.vue'
import SkinSpotForm from '../components/SkinSpotForm.vue'
import { useLoad } from '../load.js'
import { DISCLAIMER, formatDate, formatPercent, resultTitle } from '../text.js'

const router = useRouter()
const url = `/predictions/${useRoute().params.id}`
const { data: result, loading, error, load } = useLoad(() => api.get(url))
const { data: spots } = useLoad(() => api.get('/lesions'))
const spotDialog = ref(null)
const removeDialog = ref(null)
const actionError = ref('')

const levels = computed(() =>
  result.value.probabilities.map((p) => ({ name: p.name, value: p.value, text: formatPercent(p.value) })),
)

// Chạy một hành động và hiện lỗi nếu có, dùng cho các nút bên dưới.
async function run(action) {
  actionError.value = ''
  try {
    await action()
  } catch (e) {
    actionError.value = e.message
  }
}

function attach(spotId) {
  return run(async () => {
    result.value = await api.put(`${url}/lesion`, { lesion_id: spotId })
  })
}

function createSpot(newSpot) {
  return run(async () => {
    const spot = await api.post('/lesions', newSpot)
    spots.value = [spot, ...(spots.value || [])]
    spotDialog.value.close()
    await attach(spot.id)
  })
}

function remove() {
  return run(async () => {
    await api.delete(url)
    router.push('/history')
  })
}
</script>

<template>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <template v-if="result">
    <h1>Kết quả kiểm tra</h1>
    <div class="layout">
      <img class="photo" :src="result.image_url" alt="Ảnh đã tải lên" />

      <div class="details">
        <div>
          <h2>{{ resultTitle(result) }}</h2>
          <p class="meta">{{ formatDate(result.created_at) }}, mô hình: {{ result.model_name }}</p>
        </div>
        <p class="panel advice with-icon" :class="{ sun: result.see_doctor }">
          <AppIcon name="info" /><span>{{ result.advice }}</span>
        </p>

        <template v-if="result.label === 'invalid'">
          <div class="actions">
            <RouterLink class="button" to="/image-check">Chọn ảnh khác</RouterLink>
            <button class="text-link danger" type="button" @click="removeDialog.open()">Xóa</button>
          </div>
        </template>

        <template v-else>
          <section>
            <h3>Mức độ tin cậy của mô hình</h3>
            <BarList :items="levels.slice(0, 3)" />
            <details>
              <summary class="text-link">Xem tất cả kết quả</summary>
              <BarList :items="levels.slice(3)" />
            </details>
          </section>

          <section class="spot">
            <label>
              Vết da đang theo dõi
              <select :value="result.lesion_id ?? ''" @change="attach(Number($event.target.value) || null)">
                <option value="">Chưa gắn vào vết da nào</option>
                <option v-for="spot in spots" :key="spot.id" :value="spot.id">{{ spot.name }}</option>
              </select>
            </label>
            <button class="text-link" type="button" @click="spotDialog.open()">Tạo vết da mới</button>
          </section>

          <div class="actions">
            <a class="button" :href="`/api${url}/pdf`" download>Xuất phiếu PDF</a>
            <RouterLink class="button secondary" to="/image-check">Kiểm tra ảnh khác</RouterLink>
            <button class="text-link danger" type="button" @click="removeDialog.open()">Xóa</button>
          </div>
        </template>

        <p v-if="actionError" role="alert">{{ actionError }}</p>
        <div class="disclaimer">
          <p>{{ DISCLAIMER }}</p>
          <p v-if="result.model_name === 'mô phỏng'"><strong>Kết quả mô phỏng, chưa dùng model thật.</strong></p>
        </div>
      </div>
    </div>

    <AppDialog ref="spotDialog" title="Tạo vết da mới">
      <SkinSpotForm :error="actionError" @save="createSpot" />
    </AppDialog>
    <ConfirmDialog ref="removeDialog" title="Xóa kết quả này?" button="Xóa kết quả" @confirm="remove">
      Ảnh cũng bị xóa và không khôi phục được.
    </ConfirmDialog>
  </template>
</template>

<style scoped>
.layout { display: grid; grid-template-columns: 5fr 6fr; align-items: start; gap: 40px; margin-top: 28px; }
.layout > .photo { width: 100%; max-height: 520px; border-radius: var(--radius); object-fit: contain; }
.details { display: grid; gap: 24px; min-width: 0; }
.meta { margin-top: 4px; font-size: 15px; }
.advice { font-size: 20px; font-weight: 700; line-height: 1.45; }
.advice .icon { width: 24px; height: 24px; }
h3 { margin-bottom: 14px; }
details { margin-top: 8px; }
details[open] summary { margin-bottom: 8px; }
summary { cursor: pointer; }
.spot { padding-top: 20px; border-top: 1px solid var(--line); }
.disclaimer { padding-top: 20px; border-top: 1px solid var(--line); }
.disclaimer strong { color: var(--ink); }
@media (max-width: 800px) {
  .layout { grid-template-columns: 1fr; gap: 22px; margin-top: 18px; }
  .layout > .photo { max-height: 320px; }
}
</style>
