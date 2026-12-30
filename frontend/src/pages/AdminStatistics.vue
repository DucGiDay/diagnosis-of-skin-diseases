<script setup>
import { computed } from 'vue'
import { api } from '../api.js'
import BarList from '../components/BarList.vue'
import LoadStatus from '../components/LoadStatus.vue'
import { useLoad } from '../load.js'

const { data: stats, loading, error, load } = useLoad(() => api.get('/admin/stats'))

// Đổi 2026-12-30 thành 30/12/2026, ngày mới nhất lên đầu.
const days = computed(() =>
  stats.value.by_day
    .map((item) => ({ name: item.day.split('-').reverse().join('/'), value: item.count, text: item.count }))
    .reverse(),
)
const labels = computed(() =>
  stats.value.by_label.map((item) => ({ name: item.name, value: item.count, text: item.count })),
)
const highest = (items) => Math.max(...items.map((item) => item.value))
</script>

<template>
  <div class="heading"><h1>Thống kê</h1></div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <template v-if="stats">
    <p class="panel totals">
      <span><strong>{{ stats.total_predictions }}</strong> lượt kiểm tra</span>
      <span><strong>{{ stats.total_users }}</strong> người dùng</span>
    </p>
    <p v-if="!stats.total_predictions" class="empty">
      Chưa có lượt kiểm tra nào. Biểu đồ sẽ hiện khi người dùng bắt đầu kiểm tra ảnh.
    </p>
    <div v-else class="charts">
      <section>
        <h2>Lượt kiểm tra theo ngày</h2>
        <p>Tối đa 30 ngày gần nhất có lượt kiểm tra</p>
        <BarList :items="days" :max="highest(days)" />
      </section>
      <section>
        <h2>Lượt kiểm tra theo nhãn</h2>
        <p>Nhãn do mô hình gợi ý, không phải chẩn đoán</p>
        <BarList :items="labels" :max="highest(labels)" />
      </section>
    </div>
  </template>
</template>

<style scoped>
.totals { display: flex; flex-wrap: wrap; gap: 8px 48px; }
.totals strong { margin-right: 4px; font: 800 28px/1.3 Manrope, sans-serif; }
.empty { margin-top: 24px; }
.charts { display: grid; grid-template-columns: 1fr 1fr; gap: 36px 56px; margin-top: 36px; }
.charts p { margin-bottom: 18px; font-size: 15px; }
@media (max-width: 700px) {
  .charts { grid-template-columns: 1fr; }
}
</style>
