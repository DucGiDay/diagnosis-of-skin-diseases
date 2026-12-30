import { createRouter, createWebHashHistory } from 'vue-router'
import { user } from './api.js'
import About from './pages/About.vue'
import AdminArticles from './pages/AdminArticles.vue'
import AdminStatistics from './pages/AdminStatistics.vue'
import AdminUsers from './pages/AdminUsers.vue'
import Article from './pages/Article.vue'
import ArticleEditor from './pages/ArticleEditor.vue'
import Articles from './pages/Articles.vue'
import History from './pages/History.vue'
import ImageCheck from './pages/ImageCheck.vue'
import Login from './pages/Login.vue'
import NotFound from './pages/NotFound.vue'
import Register from './pages/Register.vue'
import Result from './pages/Result.vue'
import SkinSpots from './pages/SkinSpots.vue'
import SpotDetails from './pages/SpotDetails.vue'

export function homePage() {
  if (!user.value) return '/about'
  return user.value.role === 'admin' ? '/admin/statistics' : '/image-check'
}

// role: ai được vào trang. Không ghi role thì ai cũng vào được.
const routes = [
  { path: '/', redirect: homePage },
  { path: '/about', component: About, meta: { title: 'Giới thiệu' } },
  { path: '/articles', component: Articles, meta: { title: 'Kiến thức' } },
  { path: '/articles/:id', component: Article, meta: { title: 'Kiến thức' } },

  { path: '/login', component: Login, meta: { title: 'Đăng nhập', role: 'guest' } },
  { path: '/register', component: Register, meta: { title: 'Đăng ký', role: 'guest' } },

  { path: '/image-check', component: ImageCheck, meta: { title: 'Kiểm tra ảnh', role: 'user' } },
  { path: '/history', component: History, meta: { title: 'Lịch sử', role: 'user' } },
  { path: '/results/:id', component: Result, meta: { title: 'Kết quả', role: 'user' } },
  { path: '/skin-spots', component: SkinSpots, meta: { title: 'Vết da của tôi', role: 'user' } },
  { path: '/skin-spots/:id', component: SpotDetails, meta: { title: 'Chi tiết vết da', role: 'user' } },

  { path: '/admin/statistics', component: AdminStatistics, meta: { title: 'Thống kê', role: 'admin' } },
  { path: '/admin/users', component: AdminUsers, meta: { title: 'Người dùng', role: 'admin' } },
  { path: '/admin/articles', component: AdminArticles, meta: { title: 'Bài kiến thức', role: 'admin' } },
  { path: '/admin/articles/new', component: ArticleEditor, meta: { title: 'Thêm bài', role: 'admin' } },
  { path: '/admin/articles/:id', component: ArticleEditor, meta: { title: 'Sửa bài', role: 'admin' } },

  { path: '/:path(.*)*', component: NotFound, meta: { title: 'Không tìm thấy trang' } },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  // Mở trang mới thì về đầu trang, bấm Quay lại thì về chỗ đang xem.
  scrollBehavior: (to, from, savedPosition) => savedPosition || { top: 0 },
})

// Đây chỉ là phân quyền để hiện đúng trang. Backend vẫn tự kiểm tra quyền ở từng API.
router.beforeEach((to) => {
  const needed = to.meta.role
  const current = user.value?.role || 'guest'
  if (!needed || needed === current) return true
  if (current === 'guest') return { path: '/login', query: { next: to.fullPath } }
  return homePage()
})

router.afterEach((to) => {
  document.title = `${to.meta.title} | SkinSight`
})

export default router
