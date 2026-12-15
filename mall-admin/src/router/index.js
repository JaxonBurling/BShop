import { createRouter, createWebHistory } from 'vue-router'
import { useAdminStore } from '../stores/admin'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../pages/Login.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: () => import('../layouts/AdminLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'dashboard',
        component: () => import('../pages/Dashboard.vue'),
        meta: { title: '数据概览' },
      },
      {
        path: 'category',
        name: 'category',
        component: () => import('../pages/Category.vue'),
        meta: { title: '分类管理' },
      },
      {
        path: 'goods',
        name: 'goods',
        component: () => import('../pages/Goods.vue'),
        meta: { title: '商品管理' },
      },
      {
        path: 'orders',
        name: 'orders',
        component: () => import('../pages/Orders.vue'),
        meta: { title: '订单管理' },
      },
      {
        path: 'users',
        name: 'users',
        component: () => import('../pages/Users.vue'),
        meta: { title: '会员管理' },
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('../pages/Settings.vue'),
        meta: { title: '个人中心' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} · 晴川优品运营后台`
    : '晴川优品 · 运营管理后台'
  const adminStore = useAdminStore()
  if (to.meta.public) {
    if (adminStore.token) return { name: 'dashboard' }
    return true
  }
  if (!adminStore.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  return true
})

export default router
