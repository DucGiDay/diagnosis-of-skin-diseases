<script setup>
// Danh sách thanh ngang: tên, con số và một thanh dài theo giá trị. Thanh đầy khi value = max.
defineProps({
  items: Array, // [{ name, value, text }]
  max: { type: Number, default: 1 },
})
</script>

<template>
  <ul>
    <li v-for="item in items" :key="item.name">
      <span>{{ item.name }}</span>
      <strong>{{ item.text }}</strong>
      <div class="track"><div class="bar" :style="{ width: (item.value / max) * 100 + '%' }"></div></div>
    </li>
  </ul>
</template>

<style scoped>
ul { display: grid; gap: 14px; }
li { display: grid; grid-template-columns: 1fr auto; gap: 5px 16px; }
strong { font-variant-numeric: tabular-nums; }
.track { grid-column: 1 / -1; height: 8px; border-radius: 4px; background: var(--sky); }
.bar { min-width: 2px; height: 100%; border-radius: 4px; background: #2f7fe6; }
</style>
