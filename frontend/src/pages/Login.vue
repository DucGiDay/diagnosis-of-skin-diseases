<script setup>
import AccountForm from '../components/AccountForm.vue'
import ScenePanel from '../components/ScenePanel.vue'
</script>

<template>
  <ScenePanel>
    <div class="card">
      <h1>Đăng nhập</h1>
      <p v-if="$route.query.expired" role="status">Phiên đăng nhập đã hết. Hãy đăng nhập lại.</p>
      <AccountForm url="/login" button="Đăng nhập" />
      <p>
        Chưa có tài khoản?
        <RouterLink class="text-link" :to="{ path: '/register', query: $route.query }">Đăng ký</RouterLink>
      </p>
    </div>
  </ScenePanel>
</template>

<style scoped>
.card { width: min(100%, 420px); padding: 32px; border-radius: 18px; background: white; }
h1 { margin-bottom: 20px; }
.card > p { margin-top: 14px; }
[role=status] { margin: 0 0 18px; color: var(--ink); }
@media (max-width: 700px) {
  .card { padding: 22px 18px; }
}
</style>
