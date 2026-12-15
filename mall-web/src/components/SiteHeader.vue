<template>
  <header class="site-header">
    <div class="announce">
      <div class="container announce-inner">
        <span>全场包邮 · 7天无理由退换 · 正品保障</span>
        <span class="announce-note">用心挑选每一件日常好物</span>
      </div>
    </div>

    <div class="header-main">
      <div class="container header-main-inner">
        <BrandLogo />

        <form class="search" role="search" @submit.prevent="onSearch">
          <el-icon class="search-icon"><Search /></el-icon>
          <input
            v-model.trim="keyword"
            type="search"
            placeholder="搜索好物，例如：耳机、香薰、咖啡"
            aria-label="搜索商品"
          />
          <button type="submit">搜索</button>
        </form>

        <div class="actions">
          <template v-if="userStore.isLoggedIn">
            <el-dropdown trigger="click" @command="onUserCommand">
              <button class="user-trigger" type="button" aria-label="会员菜单">
                <span class="avatar">
                  <img
                    v-if="userStore.avatar"
                    :src="resolveImage(userStore.avatar)"
                    :alt="userStore.displayName"
                  />
                  <span v-else>{{ initial }}</span>
                </span>
                <span class="user-name">{{ userStore.displayName }}</span>
                <el-icon><ArrowDown /></el-icon>
              </button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="account">
                    <el-icon><User /></el-icon>个人中心
                  </el-dropdown-item>
                  <el-dropdown-item command="orders">
                    <el-icon><Tickets /></el-icon>我的订单
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout">
                    <el-icon><SwitchButton /></el-icon>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <router-link
              class="login-link"
              :to="{ name: 'login', query: { redirect: route.fullPath } }"
            >
              登录
            </router-link>
            <span class="divider">/</span>
            <router-link class="login-link" :to="{ name: 'register' }">注册</router-link>
          </template>

          <router-link class="cart-trigger" :to="{ name: 'cart' }" aria-label="购物车">
            <el-badge :value="cartStore.badgeCount" :hidden="!cartStore.badgeCount" :max="99">
              <el-icon :size="22"><ShoppingBag /></el-icon>
            </el-badge>
            <span>购物车</span>
          </router-link>
        </div>
      </div>
    </div>

    <nav class="header-nav" aria-label="商品分类导航">
      <div class="container nav-inner">
        <div class="nav-links">
          <router-link
            to="/"
            class="nav-link"
            :class="{ active: route.name === 'home' }"
          >
            首页
          </router-link>
          <router-link
            :to="{ name: 'products' }"
            class="nav-link"
            :class="{
              active: route.name === 'products' && !route.query.category_id,
            }"
          >
            全部商品
          </router-link>
          <router-link
            v-for="category in categories"
            :key="category.id"
            class="nav-link"
            :class="{
              active:
                route.name === 'products' &&
                String(route.query.category_id) === String(category.id),
            }"
            :to="{ name: 'products', query: { category_id: category.id } }"
          >
            {{ category.name }}
          </router-link>
        </div>
        <span class="nav-note">慢下来，选好东西</span>
      </div>
    </nav>
  </header>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import BrandLogo from './BrandLogo.vue'
import { getCategories } from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import { resolveImage } from '../utils/format'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const keyword = ref('')
const categories = ref([])

const initial = computed(() => {
  const name = userStore.displayName || '晴'
  return name.slice(0, 1)
})

const onSearch = () => {
  const query = keyword.value ? { keyword: keyword.value } : {}
  router.push({ name: 'products', query })
}

const onUserCommand = async (command) => {
  if (command === 'account') {
    router.push({ name: 'account' })
  } else if (command === 'orders') {
    router.push({ name: 'orders' })
  } else if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出当前账号吗？', '退出登录', {
        confirmButtonText: '退出',
        cancelButtonText: '再想想',
        type: 'warning',
      })
      userStore.logout()
      cartStore.reset()
      if (route.meta.requiresAuth) {
        router.push({ name: 'home' })
      }
      ElMessage.success('已退出登录')
    } catch (error) {
      // Cancelled by the user.
    }
  }
}

const loadCategories = async () => {
  try {
    categories.value = await getCategories()
  } catch (error) {
    categories.value = []
  }
}

const syncCart = () => {
  if (userStore.token) {
    cartStore.fetchCart().catch(() => {})
  } else {
    cartStore.reset()
  }
}

watch(
  () => route.query.keyword,
  (value) => {
    keyword.value = typeof value === 'string' ? value : ''
  },
  { immediate: true }
)

watch(() => userStore.token, syncCart, { immediate: true })
onMounted(loadCategories)
</script>

<style scoped>
.site-header {
  position: relative;
  z-index: 20;
  background: #fff;
}

.announce {
  background: var(--brand-deep);
  color: rgba(248, 244, 234, 0.88);
  font-size: 12px;
  letter-spacing: 0.06em;
}

.announce-inner {
  display: flex;
  min-height: 34px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.announce-note {
  color: rgba(248, 244, 234, 0.58);
}

.header-main {
  padding: 18px 0;
  border-bottom: 1px solid #f0ece3;
}

.header-main-inner {
  display: flex;
  align-items: center;
  gap: 28px;
}

.search {
  display: flex;
  height: 44px;
  flex: 1;
  align-items: center;
  padding: 0 6px 0 16px;
  border: 1px solid transparent;
  border-radius: 999px;
  background: #f5f1e9;
  transition: border-color 0.2s ease, background 0.2s ease, box-shadow 0.2s ease;
}

.search:focus-within {
  border-color: #b8cec4;
  background: #fff;
  box-shadow: 0 0 0 4px rgba(31, 92, 74, 0.06);
}

.search-icon {
  flex-shrink: 0;
  color: #939a94;
  font-size: 17px;
}

.search input {
  min-width: 0;
  flex: 1;
  height: 100%;
  padding: 0 12px;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--ink);
  font-size: 13px;
}

.search input::-webkit-search-cancel-button {
  cursor: pointer;
}

.search input::placeholder {
  color: #a19f97;
}

.search button {
  height: 34px;
  padding: 0 20px;
  border: 0;
  border-radius: 999px;
  background: var(--brand);
  color: #fff;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.04em;
  transition: background 0.2s ease;
}

.search button:hover {
  background: #2a7360;
}

.actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 14px;
  font-size: 14px;
}

.login-link {
  color: #3c4942;
  transition: color 0.2s ease;
}

.login-link:hover {
  color: var(--brand);
}

.divider {
  margin: 0 -8px;
  color: #c5c0b5;
}

.user-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0;
  border: 0;
  background: transparent;
  color: #3c4942;
  cursor: pointer;
  font-size: 14px;
}

.user-trigger:hover {
  color: var(--brand);
}

.avatar {
  display: inline-flex;
  width: 34px;
  height: 34px;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 14px;
  font-weight: 700;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-name {
  max-width: 88px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cart-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-left: 4px;
  color: #3c4942;
  transition: color 0.2s ease;
}

.cart-trigger:hover {
  color: var(--brand);
}

.cart-trigger :deep(.el-badge__content) {
  border: 2px solid #fff;
  background: var(--accent);
}

.header-nav {
  border-bottom: 1px solid var(--line);
  background: #fff;
}

.nav-inner {
  display: flex;
  min-height: 46px;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 30px;
  overflow-x: auto;
  scrollbar-width: none;
}

.nav-links::-webkit-scrollbar {
  display: none;
}

.nav-link {
  position: relative;
  flex-shrink: 0;
  padding: 13px 0 12px;
  color: #56615a;
  font-size: 14px;
  white-space: nowrap;
  transition: color 0.2s ease;
}

.nav-link:hover,
.nav-link.active {
  color: var(--brand);
  font-weight: 600;
}

.nav-link.active::after {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  height: 2px;
  border-radius: 2px;
  background: var(--brand);
  content: '';
}

.nav-note {
  flex-shrink: 0;
  color: #a39e94;
  font-size: 12px;
  letter-spacing: 0.08em;
}

@media (max-width: 1040px) {
  .header-main-inner {
    flex-wrap: wrap;
    gap: 14px 20px;
  }

  .search {
    order: 3;
    flex-basis: 100%;
  }

  .actions {
    margin-left: auto;
  }
}

@media (max-width: 720px) {
  .announce-note,
  .nav-note {
    display: none;
  }

  .announce-inner {
    justify-content: center;
    text-align: center;
  }

  .header-main {
    padding: 14px 0;
  }

  .header-main-inner {
    gap: 12px;
  }

  .user-name {
    max-width: 60px;
  }

  .cart-trigger span {
    display: none;
  }

  .nav-inner {
    min-height: 42px;
  }

  .nav-links {
    gap: 22px;
  }

  .nav-link {
    padding: 11px 0 10px;
    font-size: 13px;
  }

  .search {
    height: 42px;
  }
}
</style>
