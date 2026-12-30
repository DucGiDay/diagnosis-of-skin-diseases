<script setup>
// Hỏi lại trước khi làm việc không hoàn tác được. Mở bằng open(), đồng ý thì gửi sự kiện confirm.
import { ref } from 'vue'
import AppDialog from './AppDialog.vue'

defineProps({ title: String, button: String })
const emit = defineEmits(['confirm'])
const dialog = ref(null)

function confirm() {
  dialog.value.close()
  emit('confirm')
}
defineExpose({ open: () => dialog.value.open() })
</script>

<template>
  <AppDialog ref="dialog" :title="title">
    <p><slot /></p>
    <div class="actions">
      <button class="button danger" type="button" @click="confirm">{{ button }}</button>
      <button class="button secondary" type="button" autofocus @click="dialog.close()">Hủy</button>
    </div>
  </AppDialog>
</template>

<style scoped>
.actions { margin-top: 22px; }
</style>
