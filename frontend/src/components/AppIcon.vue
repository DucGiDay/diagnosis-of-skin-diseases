<script setup>
// Tên biểu tượng là id trong file public/icons.svg.
defineProps({ name: String })
</script>

<template>
  <svg class="icon" aria-hidden="true"><use :href="`/icons.svg#${name}`" /></svg>
</template>
