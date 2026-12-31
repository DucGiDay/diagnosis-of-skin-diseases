<script setup>
import { user } from '../api.js'
import AppIcon from '../components/AppIcon.vue'
import ScenePanel from '../components/ScenePanel.vue'
import { DISCLAIMER } from '../text.js'
</script>

<template>
  <ScenePanel>
    <h1>Hỗ trợ nhận diện dấu hiệu trên da qua ảnh</h1>
    <p class="lead">
      Tải ảnh vùng da để xem gợi ý của mô hình, theo dõi vết da qua các lần chụp và in phiếu mang đi khám.
    </p>
    <div v-if="!user" class="actions">
      <RouterLink class="button" to="/register">Đăng ký</RouterLink>
      <RouterLink class="button secondary" to="/login">Đăng nhập</RouterLink>
    </div>
  </ScenePanel>
  <p class="panel with-icon notice"><AppIcon name="info" /><span>{{ DISCLAIMER }}</span></p>

  <section>
    <h2>Cách dùng</h2>
    <ul class="guide">
      <li>
        <div>
          <h3>Kiểm tra ảnh</h3>
          <p>Chụp hoặc chọn ảnh vùng da. Mô hình gợi ý dấu hiệu gần nhất và mức độ tin cậy.</p>
        </div>
      </li>
      <li>
        <div>
          <h3>Theo dõi vết da</h3>
          <p>Gom ảnh của cùng một vết da, đặt hai ảnh cạnh nhau để tự so sánh theo ngày.</p>
        </div>
      </li>
      <li>
        <div>
          <h3>Mang phiếu đi khám</h3>
          <p>Xuất phiếu PDF có ảnh, ngày tải lên và chỗ trống để bác sĩ ghi chú.</p>
        </div>
      </li>
    </ul>
  </section>

  <section class="limits">
    <h2>Giới hạn của hệ thống</h2>
    <div>
      <p>
        Hệ thống chỉ nhận diện 8 nhóm tổn thương da liên quan tới ung thư. Hệ thống không nhận diện mụn, chàm,
        vảy nến.
      </p>
      <p>
        <strong>Hệ thống có thể bỏ sót ung thư.</strong> Nếu vùng da thay đổi hoặc bạn lo lắng, hãy đi khám dù kết
        quả thế nào.
      </p>
      <p>
        Trên 1.747 ảnh kiểm tra, mô hình nhận đúng trung bình 77% trên 10 nhãn. Riêng ung thư hắc tố, mô hình nhận
        ra 69% số ảnh, tức là bỏ sót gần 1/3. Với ảnh chụp thường, không qua máy soi da, mô hình chỉ nhận đúng
        khoảng 58%.
      </p>
      <p>
        Để giảm bỏ sót, hệ thống nhắc đi khám khi khả năng ung thư từ 15% trở lên, dù kết quả chính là nhãn khác.
        Trên ảnh chụp thường, 97% số ảnh ung thư được cảnh báo, đổi lại hơn 2/3 số ảnh bệnh không phải ung thư
        cũng bị cảnh báo nhầm.
      </p>
    </div>
  </section>
</template>

<style scoped>
.lead { max-width: 560px; font-size: 17px; text-wrap: balance; }
.scene .actions { justify-content: center; margin-top: 8px; }
.notice { margin-top: 20px; }
section:not(.scene) { margin-top: 44px; }
.limits { display: grid; grid-template-columns: 1fr 2fr; gap: 12px 32px; }
.limits p + p { margin-top: 12px; }
.limits strong { color: var(--ink); }
@media (max-width: 700px) {
  section:not(.scene) { margin-top: 32px; }
  .limits { grid-template-columns: 1fr; }
}
</style>
