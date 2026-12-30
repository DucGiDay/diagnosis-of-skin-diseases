<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import AppDialog from '../components/AppDialog.vue'
import AppIcon from '../components/AppIcon.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import LoadStatus from '../components/LoadStatus.vue'
import SkinSpotForm from '../components/SkinSpotForm.vue'
import { useLoad } from '../load.js'
import { formatDate } from '../text.js'

const router = useRouter()
const id = useRoute().params.id
const photos = ref([])
const compared = ref([]) // hai ảnh đang so sánh
const editDialog = ref(null)
const removeDialog = ref(null)
const actionError = ref('')

const { data: spot, loading, error, load } = useLoad(async () => {
  const [details, results] = await Promise.all([
    api.get(`/lesions/${id}`),
    api.get(`/predictions?lesion_id=${id}`),
  ])
  photos.value = results.reverse() // cũ trước, mới sau
  compared.value = [results[0], results.at(-1)] // mặc định so ảnh đầu với ảnh mới nhất
  return details
})

async function save(changes) {
  actionError.value = ''
  try {
    spot.value = await api.put(`/lesions/${id}`, changes)
    editDialog.value.close()
  } catch (e) {
    actionError.value = e.message
  }
}

async function remove() {
  try {
    await api.delete(`/lesions/${id}`)
    router.push('/skin-spots')
  } catch (e) {
    actionError.value = e.message
  }
}
</script>

<template>
  <RouterLink class="text-link" to="/skin-spots"><AppIcon name="back" />Vết da của tôi</RouterLink>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <template v-if="spot">
    <div class="heading">
      <div>
        <h1>{{ spot.name }}</h1>
        <p>{{ spot.body_part }}</p>
      </div>
      <div class="actions">
        <RouterLink class="button" :to="`/image-check?spot=${id}`"><AppIcon name="camera" />Thêm ảnh mới</RouterLink>
        <a v-if="photos.length" class="button secondary" :href="`/api/lesions/${id}/pdf`" download>Xuất phiếu PDF</a>
      </div>
    </div>
    <p class="panel sun with-icon">
      <AppIcon name="info" />
      <span>Nếu vết da thay đổi kích thước, màu sắc hoặc hình dạng, hãy đi khám bác sĩ da liễu.</span>
    </p>

    <section v-if="photos.length > 1">
      <h2>So sánh hai ảnh</h2>
      <div class="comparison">
        <div v-for="(photo, index) in compared" :key="index">
          <img class="photo" :src="photo.image_url" :alt="`Ảnh ngày ${formatDate(photo.created_at)}`" />
          <label>
            Ảnh {{ index + 1 }}
            <select v-model="compared[index]">
              <option v-for="item in photos" :key="item.id" :value="item">{{ formatDate(item.created_at) }}</option>
            </select>
          </label>
        </div>
      </div>
      <p class="hint">Ảnh chụp ở khoảng cách và ánh sáng khác nhau có thể làm vết da trông khác đi.</p>
    </section>

    <section>
      <h2>Ảnh theo ngày</h2>
      <p v-if="!photos.length">Chưa có ảnh nào. Bấm Thêm ảnh mới để bắt đầu theo dõi.</p>
      <p v-if="photos.length === 1">Mới có một ảnh. Hãy thêm ảnh để so sánh.</p>
      <ul class="photos">
        <li v-for="photo in photos" :key="photo.id">
          <RouterLink :to="`/results/${photo.id}`">
            <img class="photo" :src="photo.image_url" alt="" width="160" height="160" loading="lazy" />
            {{ formatDate(photo.created_at) }}
          </RouterLink>
        </li>
      </ul>
    </section>

    <div class="actions manage">
      <button class="text-link" type="button" @click="editDialog.open()">Sửa tên và vị trí</button>
      <button class="text-link danger" type="button" @click="removeDialog.open()">Xóa vết da</button>
    </div>
    <p v-if="actionError" role="alert">{{ actionError }}</p>

    <AppDialog ref="editDialog" title="Sửa vết da">
      <SkinSpotForm :spot="spot" :error="actionError" @save="save" />
    </AppDialog>
    <ConfirmDialog ref="removeDialog" title="Xóa vết da này?" button="Xóa vết da" @confirm="remove">
      Các kết quả đã gắn vẫn còn trong Lịch sử.
    </ConfirmDialog>
  </template>
</template>

<style scoped>
.heading { margin-top: 8px; }
.heading + .panel { margin-top: 20px; }
section { margin-top: 36px; }
section h2 { margin-bottom: 16px; }
/* Luôn đặt hai ảnh cạnh nhau, kể cả trên điện thoại, để so sánh được bằng mắt. */
.comparison { display: grid; grid-template-columns: 1fr 1fr; gap: clamp(10px, 2vw, 24px); }
.comparison > div { min-width: 0; }
.comparison .photo { width: 100%; aspect-ratio: 4 / 3; margin-bottom: 12px; border-radius: 18px; object-fit: contain; }
.photos { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 20px 16px; margin-top: 16px; }
.photos a { font-size: 14px; }
.photos a:hover { color: var(--blue); }
.photos .photo { width: 100%; height: auto; aspect-ratio: 1; margin-bottom: 6px; }
.manage { margin-top: 32px; padding-top: 12px; border-top: 1px solid var(--line); }
@media (max-width: 700px) {
  .comparison .photo { aspect-ratio: 3 / 4; }
  .comparison select { padding-inline: 8px; font-size: 14px; }
}
</style>
