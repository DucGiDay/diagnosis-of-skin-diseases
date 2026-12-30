<script setup>
import { onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import PhotoTips from '../components/PhotoTips.vue'
import { DISCLAIMER } from '../text.js'

const TYPES = ['image/jpeg', 'image/png', 'image/webp']
const MAX_SIZE = 10 * 1024 * 1024

const route = useRoute()
const router = useRouter()
const libraryInput = ref(null)
const cameraInput = ref(null)
const file = ref(null)
const previewUrl = ref('')
const dragging = ref(false)
const checking = ref(false)
const error = ref('')

function clear() {
  URL.revokeObjectURL(previewUrl.value)
  file.value = null
  previewUrl.value = ''
  error.value = ''
}

function choose(chosen) {
  if (!chosen || checking.value) return
  clear()
  if (chosen.size > MAX_SIZE) error.value = 'Ảnh quá lớn, tối đa 10 MB.'
  else if (!TYPES.includes(chosen.type)) showUnreadable()
  else {
    file.value = chosen
    previewUrl.value = URL.createObjectURL(chosen)
  }
}

function showUnreadable() {
  clear()
  error.value = 'Không đọc được ảnh. Hãy dùng ảnh JPG, PNG hoặc WEBP.'
}

function chooseFromInput(event) {
  choose(event.target.files[0])
  event.target.value = '' // để chọn lại đúng ảnh cũ vẫn có tác dụng
}

function drop(event) {
  dragging.value = false
  choose(event.dataTransfer.files[0])
}

async function check() {
  checking.value = true
  error.value = ''
  const form = new FormData()
  form.append('file', file.value)
  // Mở từ trang vết da thì ảnh mới được gắn luôn vào vết da đó.
  if (route.query.spot) form.append('lesion_id', route.query.spot)
  try {
    const result = await api.post('/predictions', form)
    router.push(`/results/${result.id}`)
  } catch (e) {
    error.value = e.message
  }
  checking.value = false
}

onUnmounted(clear)
</script>

<template>
  <div class="intro">
    <h1>Kiểm tra ảnh</h1>
    <p>{{ DISCLAIMER }}</p>
  </div>

  <section
    class="drop"
    :class="{ ready: file, dragging }"
    aria-label="Tải ảnh vùng da"
    @dragover.prevent="dragging = !checking"
    @dragleave="dragging = false"
    @drop.prevent="drop"
    @click.self="file || libraryInput.click()"
  >
    <template v-if="!file">
      <img class="prints" src="../assets/photos.svg" alt="" width="172" height="126" />
      <h2>
        <span class="desktop">Kéo và thả ảnh vào đây</span>
        <span class="mobile">Chọn ảnh vùng da</span>
      </h2>
      <p id="formats">JPG, PNG hoặc WEBP, tối đa 10 MB</p>
      <div class="actions">
        <button class="button" type="button" aria-describedby="formats" @click="libraryInput.click()">
          <AppIcon name="upload" />
          <span class="desktop">Chọn ảnh</span>
          <span class="mobile">Chọn từ thư viện</span>
        </button>
        <button class="button secondary mobile" type="button" aria-describedby="formats" @click="cameraInput.click()">
          <AppIcon name="camera" />Chụp ảnh
        </button>
      </div>
    </template>

    <template v-else>
      <img class="preview" :src="previewUrl" alt="Ảnh vùng da đã chọn" @error="showUnreadable" />
      <p v-if="checking" class="loading processing" role="status">Đang xử lý ảnh… Có thể mất vài giây.</p>
      <template v-else>
        <p>
          Ảnh chỉ được gửi đi khi bạn bấm Kiểm tra ảnh.
          <template v-if="route.query.spot">Kết quả sẽ được thêm vào vết da đang theo dõi.</template>
        </p>
        <div class="actions">
          <button class="button" type="button" @click="check"><AppIcon name="scan" />Kiểm tra ảnh</button>
          <button class="button secondary" type="button" @click="clear">Chọn ảnh khác</button>
        </div>
      </template>
    </template>

    <p v-if="error" role="alert">{{ error }}</p>
    <input ref="libraryInput" type="file" :accept="TYPES.join()" hidden @change="chooseFromInput" />
    <input ref="cameraInput" type="file" accept="image/*" capture="environment" hidden @change="chooseFromInput" />
  </section>

  <p class="saved">
    <AppIcon name="history" />
    <span>Kết quả được tự động lưu trong <RouterLink class="text-link" to="/history">Lịch sử</RouterLink>.</span>
  </p>
  <PhotoTips />
</template>

<style scoped>
.intro { text-align: center; }
.intro p { margin: 12px auto clamp(26px, 3.8vh, 40px); text-wrap: balance; }
.drop {
  position: relative;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: clamp(338px, 42vh, 406px); padding: 32px 20px; cursor: pointer;
  border-radius: var(--radius); text-align: center;
  background: var(--sky) url(../assets/lake.svg) center bottom / 100% auto no-repeat;
}
.drop::before {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  border: 2px dashed #5da7ee; border-radius: inherit; transition: border-color .18s;
}
.drop.dragging::before { border-color: var(--blue); border-style: solid; }
.drop h2 { font-size: 24px; }
.drop > [role=alert] { margin-top: 14px; }
.drop .actions { justify-content: center; margin-top: 23px; }
.prints { margin-bottom: 16px; transition: transform .38s cubic-bezier(.2, .9, .2, 1); }
.dragging .prints { transform: translateY(-7px) rotate(-6deg); }
#formats { margin-top: 7px; color: #2f567e; font-size: 15px; }

/* Đã chọn ảnh thì bỏ cảnh hồ để người dùng nhìn rõ ảnh của mình. */
.drop.ready { padding-block: 24px; background-image: none; cursor: default; }
.drop.ready::before { border: 1px solid #8bc6f8; }
.ready p { margin-top: 14px; font-size: 15px; }
.ready .actions { margin-top: 16px; }
.preview { max-height: min(36vh, 320px); border-radius: 12px; object-fit: contain; }
.ready .processing { padding-block: 14px; color: var(--ink); font-weight: 700; }

.saved { display: flex; align-items: center; justify-content: center; gap: 8px; margin-top: 16px; font-size: 14px; }
.saved .icon { width: 17px; height: 17px; }

.mobile { display: none; }
@media (max-width: 700px), (pointer: coarse) {
  .desktop { display: none; }
  .mobile { display: inline; }
  .button.mobile { display: inline-flex; }
}
@media (max-width: 700px) {
  .intro p { margin: 9px auto 22px; font-size: 15px; }
  .drop { min-height: 320px; padding: 22px 12px 58px; background-size: 108% auto; }
  .prints { width: 126px; height: auto; margin-bottom: 12px; }
  .drop h2 { font-size: 21px; }
  #formats { margin-top: 5px; font-size: 14px; }
  .drop .actions { gap: 8px; margin-top: 18px; }
  .drop .button { gap: 7px; padding: 0 14px; font-size: 14px; }
  .saved { margin-top: 12px; font-size: 13px; }
}
</style>
