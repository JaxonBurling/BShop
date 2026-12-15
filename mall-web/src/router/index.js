import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/',
    component: () => import('../layouts/ShopLayout.vue'),
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('../pages/Home.vue'),
        meta: { title: '精选生活好物' },
      },
      {
        path: 'products',
        name: 'products',
        component: () => import('../pages/ProductList.vue'),
        meta: { title: '全部商品' },
      },
      {
        path: 'product/:id',
        name: 'product',
        component: () => import('../pages/ProductDetail.vue'),
        meta: { title: '商品详情' },
      },
      {
        path: 'cart',
        name: 'cart',
        component: () => import('../pages/Cart.vue'),
        meta: { title: '购物车', requiresAuth: true },
      },
      {
        path: 'checkout',
        name: 'checkout',
        component: () => import('../pages/Checkout.vue'),
        meta: { title: '确认订单', requiresAuth: true },
      },
      {
        path: 'orders',
        name: 'orders',
        component: () => import('../pages/Orders.vue'),
        meta: { title: '我的订单', requiresAuth: true },
      },
      {
        path: 'orders/:id',
        name: 'orderDetail',
        component: () => import('../pages/OrderDetail.vue'),
        meta: { title: '订单详情', requiresAuth: true },
      },
      {
        path: 'account',
        name: 'account',
        component: () => import('../pages/Account.vue'),
        meta: { title: '个人中心', requiresAuth: true },
      },
      {
        path: ':pathMatch(.*)*',
        name: 'notFound',
        component: () => import('../pages/NotFound.vue'),
        meta: { title: '页面未找到' },
      },
    ],
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../pages/Auth.vue'),
    props: { mode: 'login' },
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../pages/Auth.vue'),
    props: { mode: 'register' },
    meta: { title: '注册' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · 晴川优品` : '晴川优品 · 精选生活好物'
  const userStore = useUserStore()
  if (to.meta.requiresAuth && !userStore.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (userStore.token && ['login', 'register'].includes(to.name)) {
    return { name: 'home' }
  }
  return true
})

export default router
