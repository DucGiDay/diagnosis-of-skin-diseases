<script setup>
// Khung trời xanh có cảnh hồ, dùng cho trang trống, đăng nhập và phần đầu trang Giới thiệu.
</script>

<template>
  <section class="scene"><slot /></section>
</template>

<style scoped>
.scene {
  display: grid; place-items: center; align-content: center; gap: 14px;
  min-height: 380px; padding: 40px 24px 96px;
  border-radius: var(--radius); text-align: center;
  background: var(--sky) url(../assets/lake.svg) center bottom / 100% auto no-repeat;
}
@media (max-width: 700px) {
  .scene { min-height: 320px; padding: 28px 16px 72px; background-size: 108% auto; }
}
</style>
