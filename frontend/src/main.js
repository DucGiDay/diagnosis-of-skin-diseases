import { createApp } from 'vue'
import App from './App.vue'
import { loadUser } from './api.js'
import router from './router.js'
import './style.css'

// Biết ai đang đăng nhập trước rồi mới mở trang, để phân quyền đúng ngay từ đầu.
await loadUser()
createApp(App).use(router).mount('#app')
