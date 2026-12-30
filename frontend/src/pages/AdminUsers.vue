<script setup>
import { computed, ref } from 'vue'
import { api } from '../api.js'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import LoadStatus from '../components/LoadStatus.vue'
import { useLoad } from '../load.js'
import { formatDay } from '../text.js'

const { data: users, loading, error, load } = useLoad(() => api.get('/admin/users'))
const keyword = ref('')
const actionError = ref('')
const shown = computed(() =>
  users.value.filter((u) => u.username.toLowerCase().includes(keyword.value.trim().toLowerCase())),
)

const lockDialog = ref(null)
const chosen = ref(null) // tài khoản đang hỏi có khóa không

function askLock(account) {
  chosen.value = account
  lockDialog.value.open()
}

async function toggleLock(account) {
  actionError.value = ''
  try {
    const saved = await api.put(`/admin/users/${account.id}/locked`, { locked: !account.locked })
    account.locked = saved.locked
  } catch (e) {
    actionError.value = e.message
  }
}
</script>

<template>
  <div class="heading">
    <h1>Người dùng</h1>
    <label v-if="users?.length" class="search">
      Tìm theo tên đăng nhập
      <input v-model="keyword" type="search" />
    </label>
  </div>
  <LoadStatus :loading="loading" :error="error" @retry="load" />
  <p v-if="actionError" role="alert">{{ actionError }}</p>
  <template v-if="users">
    <p v-if="!users.length">Chưa có ai đăng ký.</p>
    <p v-else-if="!shown.length">Không tìm thấy người dùng.</p>
    <table v-else>
      <thead>
        <tr><th>Tên đăng nhập</th><th>Ngày tạo</th><th>Trạng thái</th><th>Thao tác</th></tr>
      </thead>
      <tbody>
        <tr v-for="account in shown" :key="account.id">
          <td class="name">{{ account.username }}</td>
          <td>{{ formatDay(account.created_at) }}</td>
          <td :class="{ locked: account.locked }">{{ account.locked ? 'Đã khóa' : 'Đang hoạt động' }}</td>
          <td class="action">
            <button v-if="account.locked" class="text-link" type="button" @click="toggleLock(account)">Mở khóa</button>
            <button v-else class="text-link danger" type="button" @click="askLock(account)">Khóa</button>
          </td>
        </tr>
      </tbody>
    </table>
  </template>

  <ConfirmDialog
    ref="lockDialog"
    :title="`Khóa tài khoản ${chosen?.username}?`"
    button="Khóa tài khoản"
    @confirm="toggleLock(chosen)"
  >
    Người này sẽ không dùng được web cho tới khi bạn mở khóa.
  </ConfirmDialog>
</template>

<style scoped>
.search { display: flex; align-items: center; gap: 12px; font-size: 15px; white-space: nowrap; }
.search input { min-height: 44px; margin: 0; }
table { width: 100%; border-collapse: collapse; text-align: left; }
th { padding: 10px 12px 10px 0; color: var(--muted); font-size: 14px; font-weight: 650; }
td { padding: 8px 12px 8px 0; border-top: 1px solid var(--line); }
.name { font-weight: 750; overflow-wrap: anywhere; }
.locked { color: var(--danger); font-weight: 650; }
th:last-child, .action { padding-right: 0; text-align: right; }

/* Màn hình nhỏ: mỗi người thành hai dòng, nút nằm bên phải. */
@media (max-width: 700px) {
  .search { flex: 1 1 100%; flex-wrap: wrap; gap: 6px; }
  thead { display: none; }
  tr { display: grid; grid-template-columns: auto 1fr auto; column-gap: 12px; padding: 10px 0; border-top: 1px solid var(--line); }
  td { padding: 0; border: 0; font-size: 14px; }
  .name { grid-column: 1 / 3; font-size: 16px; }
  .action { grid-area: 1 / 3 / 3 / 4; align-self: center; }
}
</style>
