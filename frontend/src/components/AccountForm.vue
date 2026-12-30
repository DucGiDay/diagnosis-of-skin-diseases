<script setup>
// Form dùng chung cho đăng nhập và đăng ký.
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, user } from '../api.js'
import { homePage } from '../router.js'

const props = defineProps({ url: String, button: String, isNew: Boolean })
const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const sending = ref(false)
const error = ref('')

async function submit() {
  sending.value = true
  error.value = ''
  try {
    user.value = await api.post(props.url, { username: username.value, password: password.value })
    router.push(route.query.next || homePage())
  } catch (e) {
    error.value = e.message
  }
  sending.value = false
}
</script>

<template>
  <form class="form" @submit.prevent="submit">
    <label>
      Tên đăng nhập
      <input v-model="username" required autocomplete="username" />
      <small v-if="isNew" class="hint">Từ 3 đến 30 ký tự</small>
    </label>
    <label>
      Mật khẩu
      <input
        v-model="password"
        type="password"
        required
        :autocomplete="isNew ? 'new-password' : 'current-password'"
      />
      <small v-if="isNew" class="hint">Ít nhất 8 ký tự</small>
    </label>
    <p v-if="error" role="alert">{{ error }}</p>
    <button class="button" :disabled="sending">{{ sending ? 'Đang gửi…' : button }}</button>
  </form>
</template>
