<script setup>
// Hộp thoại dùng chung. Trang cha mở bằng open() và đóng bằng close().
import { nextTick, ref } from 'vue'
import AppIcon from './AppIcon.vue'

defineProps({ title: String })
const dialog = ref(null)
const isOpen = ref(false) // đóng thì bỏ nội dung, để lần mở sau form trống trở lại

async function open() {
  isOpen.value = true
  await nextTick()
  dialog.value.showModal()
}
function close() {
  dialog.value.close()
}
defineExpose({ open, close })
</script>

<template>
  <dialog ref="dialog" :aria-label="title" @close="isOpen = false">
    <div class="top">
      <h2>{{ title }}</h2>
      <button class="icon-button" type="button" aria-label="Đóng" @click="close"><AppIcon name="close" /></button>
    </div>
    <slot v-if="isOpen" />
  </dialog>
</template>

<style scoped>
dialog {
  width: min(520px, 100% - 32px); padding: 24px;
  border: 0; border-radius: var(--radius); color: var(--ink);
}
dialog::backdrop { background: rgb(11 30 61 / .46); }
.top { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
@media (max-width: 700px) {
  dialog { padding: 16px; }
}
</style>
