<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, user } from './api.js'
import AppIcon from './components/AppIcon.vue'
import { homePage } from './router.js'

const route = useRoute()
const router = useRouter()
const header = ref(null)
const menuOpen = ref(false) // chỉ dùng trên màn hình nhỏ

const menus = {
  guest: [
    { path: '/about', name: 'Giới thiệu', icon: 'info' },
    { path: '/articles', name: 'Kiến thức', icon: 'book' },
  ],
  user: [
    { path: '/image-check', name: 'Kiểm tra ảnh', icon: 'scan' },
    { path: '/history', name: 'Lịch sử', icon: 'history' },
    { path: '/skin-spots', name: 'Vết da của tôi', icon: 'folder' },
    { path: '/articles', name: 'Kiến thức', icon: 'book' },
    { path: '/about', name: 'Giới thiệu', icon: 'info' },
  ],
  admin: [
    { path: '/admin/statistics', name: 'Thống kê', icon: 'chart' },
    { path: '/admin/users', name: 'Người dùng', icon: 'user' },
    { path: '/admin/articles', name: 'Bài kiến thức', icon: 'book' },
  ],
}
const menu = computed(() => menus[user.value?.role || 'guest'])

// Trang con như /skin-spots/3 vẫn đánh dấu mục cha là đang mở. Trang kết quả thuộc về Lịch sử.
function current(path) {
  const openPath = route.path.replace('/results', '/history')
  return openPath.startsWith(path) ? 'page' : null
}

function closeWhenClickOutside(event) {
  if (!header.value.contains(event.target)) menuOpen.value = false
}
onMounted(() => document.addEventListener('click', closeWhenClickOutside))
onUnmounted(() => document.removeEventListener('click', closeWhenClickOutside))
watch(() => route.path, () => (menuOpen.value = false))

async function logout() {
  try {
    await api.post('/logout')
  } catch (e) {
    alert(e.message)
    return
  }
  user.value = null
  router.push('/about')
}
</script>

<template>
  <header ref="header" @keydown.esc="menuOpen = false">
    <div class="bar">
      <RouterLink class="brand" :to="homePage()">SkinSight</RouterLink>
      <button
        class="icon-button toggle"
        type="button"
        aria-label="Danh mục"
        aria-controls="navigation"
        :aria-expanded="menuOpen"
        @click="menuOpen = !menuOpen"
      >
        <AppIcon name="menu" />
      </button>
      <nav id="navigation" :class="{ open: menuOpen }" aria-label="Điều hướng chính">
        <RouterLink v-for="item in menu" :key="item.path" :to="item.path" :aria-current="current(item.path)">
          <AppIcon :name="item.icon" />{{ item.name }}
        </RouterLink>
        <button v-if="user" class="account" type="button" @click="logout">
          <AppIcon name="logout" />Đăng xuất
        </button>
        <template v-else>
          <RouterLink class="account" to="/login" :aria-current="current('/login')">
            <AppIcon name="login" />Đăng nhập
          </RouterLink>
          <RouterLink to="/register" :aria-current="current('/register')">
            <AppIcon name="user" />Đăng ký
          </RouterLink>
        </template>
      </nav>
    </div>
  </header>
  <main>
    <!-- key giúp trang tải lại dữ liệu khi chỉ đổi id trên địa chỉ -->
    <RouterView :key="$route.path" />
  </main>
</template>

<style scoped>
header { position: relative; z-index: 1; background: var(--header-blue); color: white; }
.bar {
  display: flex; align-items: center;
  width: min(100% - 2 * var(--space), 1280px); height: 78px; margin: auto;
}
.brand { font: 700 20px/1.3 "Instrument Sans", Manrope, sans-serif; letter-spacing: -.025em; }
.brand:hover, .toggle:hover { color: #d5edff; }
.brand:focus-visible, .toggle:focus-visible { outline-color: var(--sun); }
.toggle { display: none; }

nav { display: flex; flex: 1; align-items: center; gap: clamp(20px, 2.5vw, 40px); height: 100%; }
nav a, nav button {
  position: relative; display: flex; align-items: center; gap: 9px; height: 100%;
  color: #e6f3ff; font-size: 15px; font-weight: 650; white-space: nowrap;
}
/* Hai khoảng trống tự giãn này đẩy menu vào giữa và phần tài khoản sang phải. */
nav > :first-child, .account { margin-left: auto; }
nav [aria-current] { font-weight: 800; }

@media (min-width: 961px) {
  nav :is([aria-current], a:hover, button:hover) { color: white; }
  nav :is(a, button):hover:not([aria-current]) { text-decoration: underline; text-underline-offset: 6px; }
  nav :is(a, button):focus-visible { outline: 2px solid var(--sun); outline-offset: -2px; }
  nav [aria-current]::after {
    content: ""; position: absolute; inset: auto 0 10px; height: 3px;
    border-radius: 3px; background: var(--sun);
  }
}
@media (min-width: 961px) and (max-height: 820px) {
  .bar { height: 68px; }
}
@media (max-width: 1100px) {
  nav { gap: 18px; }
  nav a, nav button { gap: 6px; font-size: 14px; }
}
@media (max-width: 960px) {
  .bar { justify-content: space-between; height: 66px; }
  .toggle { display: flex; margin-right: -10px; }
  .toggle .icon { width: 24px; height: 24px; }
  nav {
    position: absolute; inset: 100% 0 auto; display: none; height: auto;
    padding: 8px var(--space) 18px; background: white; box-shadow: 0 12px 16px #18366014;
  }
  nav.open { display: block; }
  nav a, nav button { width: 100%; height: 48px; gap: 12px; color: #304f76; font-size: 16px; }
  nav :is([aria-current], a:hover, button:hover) { color: var(--blue); }
  .account { margin-top: 8px; border-top: 1px solid var(--line); }
}
@media (max-width: 700px) {
  .bar { height: 60px; }
  .brand { font-size: 18px; }
}
</style>
