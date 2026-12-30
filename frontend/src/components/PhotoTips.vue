<script setup>
// Hướng dẫn chụp ảnh ở trang Kiểm tra ảnh, kèm hộp thoại xem ví dụ.
import { ref } from 'vue'
import AppDialog from './AppDialog.vue'
import AppIcon from './AppIcon.vue'

const examples = ref(null)
</script>

<template>
  <section>
    <div class="top">
      <h2>Hướng dẫn chụp ảnh</h2>
      <button class="text-link" type="button" aria-haspopup="dialog" @click="examples.open()">
        Xem ví dụ<AppIcon name="next" />
      </button>
    </div>
    <ul class="guide">
      <li>
        <img src="../assets/light.svg" width="72" height="72" alt="" />
        <div>
          <h3>Đủ ánh sáng</h3>
          <p>Chọn nơi sáng đều, tránh để bóng điện thoại che vùng da.</p>
        </div>
      </li>
      <li>
        <img src="../assets/focus.svg" width="72" height="72" alt="" />
        <div>
          <h3>Lấy nét</h3>
          <p>Giữ chắc điện thoại, chạm vào vùng da để lấy nét.</p>
        </div>
      </li>
      <li>
        <img src="../assets/frame.svg" width="72" height="72" alt="" />
        <div>
          <h3>Căn giữa khung hình</h3>
          <p>Đặt vùng da ở giữa ảnh và lấy trọn phần viền xung quanh.</p>
        </div>
      </li>
    </ul>
  </section>

  <AppDialog ref="examples" title="Ví dụ chụp vùng da">
    <div class="comparison">
      <figure>
        <div class="sample">
          <img src="../assets/sample.svg" width="200" height="158" alt="Vết da rõ nét nằm trọn trong khung hình" />
        </div>
        <figcaption>Đủ sáng, rõ nét</figcaption>
      </figure>
      <figure>
        <div class="sample dim">
          <img src="../assets/sample.svg" width="200" height="158" alt="Ảnh tối, vết da bị mờ và bị cắt ở mép phải" />
        </div>
        <figcaption>Nên chụp lại</figcaption>
      </figure>
    </div>
    <p>
      Ảnh bên phải bị tối, mờ và mất một phần viền. Hãy chụp sao cho thấy rõ cả vết da và vùng da xung quanh
      như hình bên trái.
    </p>
  </AppDialog>
</template>

<style scoped>
section { margin-top: clamp(24px, 4vh, 44px); }
.top { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.top .text-link { font-size: 15px; white-space: nowrap; }
.comparison { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 18px; text-align: center; font-weight: 750; }
.sample { margin-bottom: 8px; border-radius: 12px; overflow: hidden; }
.sample img { width: 100%; height: auto; }
.dim img { transform: translateX(41%) scale(1.9); filter: blur(4px) brightness(.63); }
</style>
