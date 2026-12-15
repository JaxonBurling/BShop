<template>
  <article class="product-card">
    <div class="thumb">
      <router-link
        class="thumb-link"
        :to="{ name: 'product', params: { id: product.id } }"
        :aria-label="product.name"
      >
        <img
          :src="image"
          :alt="product.name"
          loading="lazy"
          @error="handleImageError"
        />
      </router-link>
      <span v-if="product.stock <= 0" class="badge sold-out">已售罄</span>
      <span v-else-if="saving > 0" class="badge">立省 ¥{{ saving.toFixed(0) }}</span>
      <button
        v-if="product.stock > 0"
        class="quick-add"
        type="button"
        :disabled="adding"
        aria-label="加入购物车"
        title="加入购物车"
        @click="quickAdd"
      >
        <el-icon><Plus /></el-icon>
      </button>
    </div>

    <div class="info">
      <div class="meta">
        <span>{{ product.category_name }}</span>
        <span>已售 {{ product.sales }}</span>
      </div>
      <router-link :to="{ name: 'product', params: { id: product.id } }" class="name-link">
        <h3 class="line-clamp-2">{{ product.name }}</h3>
      </router-link>
      <p class="subtitle line-clamp-1">{{ product.subtitle }}</p>
      <div class="price-row">
        <span class="price">
          <span class="symbol">¥</span>{{ formatPrice(product.price) }}
        </span>
        <span
          v-if="product.original_price && product.original_price > product.price"
          class="price-original"
        >
          ¥{{ formatPrice(product.original_price) }}
        </span>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import { formatPrice, handleImageError, resolveImage } from '../utils/format'

const props = defineProps({
  product: {
    type: Object,
    required: true,
  },
})

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()
const adding = ref(false)

const image = computed(() => resolveImage(props.product.picture))
const saving = computed(() => {
  const original = Number(props.product.original_price)
  const price = Number(props.product.price)
  return Number.isFinite(original) && original > price ? original - price : 0
})

const quickAdd = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录后再加入购物车')
    router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }
  if (adding.value) return
  adding.value = true
  try {
    await cartStore.addItem(props.product.id, 1)
  } catch (error) {
    // The request interceptor already shows the error message.
  } finally {
    adding.value = false
  }
}
</script>

<style scoped>
.product-card {
  overflow: hidden;
  border: 1px solid transparent;
  border-radius: 18px;
  background: #fff;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.product-card:hover {
  transform: translateY(-5px);
  border-color: #ebe4d8;
  box-shadow: 0 22px 40px rgba(31, 42, 36, 0.09);
}

.thumb {
  position: relative;
  overflow: hidden;
  aspect-ratio: 1 / 1.04;
  background: #eee9df;
}

.thumb-link {
  display: block;
  width: 100%;
  height: 100%;
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.6s ease;
}

.product-card:hover .thumb img {
  transform: scale(1.04);
}

.badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.badge.sold-out {
  background: #7a7a72;
}

.quick-add {
  position: absolute;
  right: 12px;
  bottom: 12px;
  display: inline-flex;
  width: 38px;
  height: 38px;
  align-items: center;
  justify-content: center;
  border: 0;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 8px 20px rgba(23, 39, 32, 0.16);
  color: var(--brand);
  cursor: pointer;
  font-size: 18px;
  opacity: 0;
  transform: translateY(6px);
  transition: opacity 0.2s ease, transform 0.2s ease, background 0.2s ease, color 0.2s ease;
}

.product-card:hover .quick-add,
.quick-add:focus-visible {
  opacity: 1;
  transform: translateY(0);
}

.quick-add:hover {
  background: var(--brand);
  color: #fff;
}

.quick-add:disabled {
  cursor: wait;
  opacity: 0.6;
}

.info {
  padding: 15px 16px 17px;
}

.meta {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  color: #9a978d;
  font-size: 11px;
  letter-spacing: 0.02em;
}

.name-link h3 {
  min-height: 42px;
  margin: 8px 0 6px;
  color: var(--ink);
  font-size: 15px;
  font-weight: 600;
  line-height: 1.4;
  transition: color 0.2s ease;
}

.name-link:hover h3 {
  color: var(--brand);
}

.subtitle {
  margin: 0 0 12px;
  color: #8d938d;
  font-size: 12px;
}

.price-row {
  display: flex;
  align-items: baseline;
}

.price-row .price {
  font-size: 21px;
}

@media (hover: none) {
  .quick-add {
    opacity: 1;
    transform: none;
  }
}

@media (max-width: 560px) {
  .info {
    padding: 12px 12px 14px;
  }

  .name-link h3 {
    min-height: 40px;
    font-size: 14px;
  }

  .price-row .price {
    font-size: 18px;
  }

  .meta {
    font-size: 10px;
  }
}
</style>
