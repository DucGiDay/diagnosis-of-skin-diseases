<script setup>
// Form tạo hoặc sửa vết da. Trang cha nhận dữ liệu qua sự kiện save rồi tự gọi API.
import { ref } from 'vue'
import { useLoad } from '../load.js'
import { api } from '../api.js'

const props = defineProps({ spot: Object, error: String })
defineEmits(['save'])
const name = ref(props.spot?.name || '')
const bodyPart = ref(props.spot?.body_part || '')
const { data: bodyParts, error: loadError } = useLoad(() => api.get('/body-parts'))
</script>

<template>
  <form class="form" @submit.prevent="$emit('save', { name, body_part: bodyPart })">
    <label>
      Tên vết da
      <input v-model="name" required maxlength="50" placeholder="Ví dụ: Nốt ở vai trái" autofocus />
    </label>
    <label>
      Vị trí trên cơ thể
      <select v-model="bodyPart" required>
        <option value="" disabled>Chọn vị trí</option>
        <option v-for="part in bodyParts" :key="part">{{ part }}</option>
      </select>
    </label>
    <p v-if="error || loadError" role="alert">{{ error || loadError }}</p>
    <div class="actions">
      <button class="button">{{ spot ? 'Lưu thay đổi' : 'Tạo vết da' }}</button>
    </div>
  </form>
</template>
