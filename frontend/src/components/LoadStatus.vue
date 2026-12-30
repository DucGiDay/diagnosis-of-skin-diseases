<script setup>
defineProps({ loading: Boolean, error: String })
defineEmits(['retry'])
</script>

<template>
  <p v-if="loading" class="loading status" role="status">Đang tải…</p>
  <div v-else-if="error" class="status">
    <p role="alert">{{ error }}</p>
    <button class="button secondary" type="button" @click="$emit('retry')">Thử lại</button>
  </div>
</template>

<style scoped>
.status { display: flex; flex-wrap: wrap; align-items: center; gap: 14px; padding-block: 24px; }
.loading { gap: 0; }
</style>
