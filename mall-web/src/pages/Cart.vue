<template>
  <div class="page-shell cart-page">
    <div class="container">
      <header class="cart-head">
        <div>
          <p class="eyebrow">SHOPPING BAG</p>
          <h1 class="page-title">购物车</h1>
          <p class="page-desc">把喜欢的先放进购物车，再慢慢决定带哪些回家。</p>
        </div>
        <router-link class="continue-link" :to="{ name: 'products' }">
          <el-icon><ArrowLeft /></el-icon>
          继续逛逛
        </router-link>
      </header>

      <div v-if="initializing" class="cart-loading surface" v-loading="true"></div>

      <div v-else-if="cartStore.isEmpty" class="empty-card surface">
        <EmptyPanel
          icon="ShoppingBag"
          title="购物车还是空的"
          description="去挑几件喜欢的日常好物，让生活多一点小确幸。"
        >
          <el-button type="primary" size="large" round @click="router.push({ name: 'products' })">
            去挑选好物
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </EmptyPanel>
      </div>

      <div v-else class="cart-layout" v-loading="cartStore.loading">
        <section class="cart-list surface">
          <div class="cart-list-head">
            <span>商品信息</span>
            <span>单价</span>
            <span>数量</span>
            <span>小计</span>
            <span></span>
          </div>

          <div
            v-for="item in cartStore.items"
            :key="item.id"
            class="cart-row"
            :class="{ unavailable: !item.available }"
          >
            <div class="product-cell">
              <router-link
                class="product-image"
                :to="{ name: 'product', params: { id: item.product.id } }"
              >
                <img
                  :src="resolveImage(item.product.picture)"
                  :alt="item.product.name"
                  @error="handleImageError"
                />
              </router-link>
              <div class="product-info">
                <router-link
                  class="product-name line-clamp-2"
                  :to="{ name: 'product', params: { id: item.product.id } }"
                >
                  {{ item.product.name }}
                </router-link>
                <p class="product-spec">{{ item.product.spec }}</p>
                <span v-if="!item.on_sale" class="stock-warning">
                  <el-icon><WarningFilled /></el-icon>商品已下架，请移除
                </span>
                <span v-else-if="!item.available" class="stock-warning">
                  <el-icon><WarningFilled /></el-icon>库存不足，当前仅剩 {{ item.stock }} 件
                </span>
              </div>
            </div>

            <div class="unit-price">¥{{ formatPrice(item.product.price) }}</div>

            <div class="quantity-cell">
              <el-input-number
                :model-value="item.quantity"
                :min="1"
                :max="Math.max(1, item.stock)"
                :disabled="!item.on_sale || updatingId === item.id"
                size="small"
                @change="(value) => changeQuantity(item, value)"
              />
            </div>

            <div class="subtotal">¥{{ formatPrice(item.subtotal) }}</div>

            <button
              type="button"
              class="remove-btn"
              aria-label="移除商品"
              title="移除商品"
              @click="removeItem(item)"
            >
              <el-icon><Delete /></el-icon>
            </button>
          </div>

          <div class="cart-list-foot">
            <button type="button" class="clear-btn" @click="clearAll">
              <el-icon><Delete /></el-icon>
              清空购物车
            </button>
            <span>共 {{ cartStore.summary.item_count }} 种商品</span>
          </div>
        </section>

        <aside class="summary-card surface">
          <h2>订单小计</h2>
          <div class="summary-row">
            <span>商品件数</span>
            <strong>{{ cartStore.summary.total_quantity }} 件</strong>
          </div>
          <div class="summary-row">
            <span>商品合计</span>
            <strong>¥{{ formatPrice(cartStore.summary.total_amount) }}</strong>
          </div>
          <div class="summary-row">
            <span>运费</span>
            <strong class="free">免运费</strong>
          </div>

          <div class="summary-total">
            <span>应付总额</span>
            <span class="price">
              <span class="symbol">¥</span>{{ formatPrice(cartStore.summary.total_amount) }}
            </span>
          </div>

          <el-button
            type="primary"
            size="large"
            round
            class="checkout-btn"
            :disabled="!cartStore.summary.checkout_ready"
            @click="goCheckout"
          >
            去结算
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
          <p v-if="!cartStore.summary.checkout_ready" class="checkout-hint">
            请先移除或调整已下架、库存不足的商品。
          </p>

          <div class="summary-trust">
            <span><el-icon><CircleCheck /></el-icon>正品保障</span>
            <span><el-icon><Van /></el-icon>全场包邮</span>
            <span><el-icon><RefreshLeft /></el-icon>7天无理由</span>
          </div>
        </aside>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import EmptyPanel from '../components/EmptyPanel.vue'
import { useCartStore } from '../stores/cart'
import { formatPrice, handleImageError, resolveImage } from '../utils/format'

const router = useRouter()
const cartStore = useCartStore()
const initializing = ref(true)
const updatingId = ref(null)

const loadCart = async () => {
  initializing.value = true
  try {
    await cartStore.fetchCart()
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    initializing.value = false
  }
}

const changeQuantity = async (item, value) => {
  if (!Number.isFinite(Number(value)) || value === item.quantity) return
  updatingId.value = item.id
  try {
    await cartStore.updateQuantity(item.id, Number(value))
  } catch (error) {
    // Keep the previous quantity when the backend rejects the change.
  } finally {
    updatingId.value = null
  }
}

const removeItem = async (item) => {
  try {
    await ElMessageBox.confirm(
      `确定要从购物车移除「${item.product.name}」吗？`,
      '移除商品',
      {
        confirmButtonText: '移除',
        cancelButtonText: '再想想',
        type: 'warning',
      }
    )
    await cartStore.removeItem(item.id)
  } catch (error) {
    // Cancelled by the user, or the request interceptor already showed an error.
  }
}

const clearAll = async () => {
  try {
    await ElMessageBox.confirm('确定要清空购物车中的全部商品吗？', '清空购物车', {
      confirmButtonText: '清空',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await cartStore.clear()
  } catch (error) {
    // Cancelled by the user.
  }
}

const goCheckout = () => {
  if (!cartStore.summary.checkout_ready) return
  router.push({ name: 'checkout' })
}

onMounted(loadCart)
</script>

<style scoped>
.cart-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 28px;
}

.continue-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding-bottom: 4px;
  border-bottom: 1px solid #c9c2b6;
  color: #59655e;
  font-size: 13px;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.continue-link:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.cart-loading {
  min-height: 320px;
}

.empty-card {
  overflow: hidden;
}

.cart-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 330px;
  gap: 26px;
  align-items: start;
}

.cart-list {
  overflow: hidden;
}

.cart-list-head,
.cart-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 86px 136px 94px 28px;
  align-items: center;
  gap: 16px;
}

.cart-list-head {
  min-height: 48px;
  padding: 0 24px;
  border-bottom: 1px solid #eee8dd;
  background: #faf8f3;
  color: #9a968c;
  font-size: 12px;
}

.cart-list-head span:nth-child(2),
.cart-list-head span:nth-child(3),
.cart-list-head span:nth-child(4) {
  text-align: center;
}

.cart-row {
  padding: 22px 24px;
  border-bottom: 1px solid #f0ebe1;
  transition: background 0.2s ease;
}

.cart-row:hover {
  background: #fdfcf9;
}

.cart-row.unavailable {
  background: #fcfaf7;
}

.cart-row.unavailable .product-image img {
  opacity: 0.55;
}

.product-cell {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.product-image {
  display: block;
  width: 82px;
  height: 82px;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 13px;
  background: #eee9df;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  min-width: 0;
}

.product-name {
  color: var(--ink);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.5;
  transition: color 0.2s ease;
}

.product-name:hover {
  color: var(--brand);
}

.product-spec {
  margin: 6px 0 0;
  color: #a09b91;
  font-size: 12px;
  line-height: 1.5;
}

.stock-warning {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-top: 7px;
  color: #b16e4a;
  font-size: 11px;
}

.unit-price,
.subtotal {
  color: #4f5b54;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 14px;
  text-align: center;
}

.subtotal {
  color: var(--brand-deep);
  font-size: 16px;
  font-weight: 700;
}

.quantity-cell {
  display: flex;
  justify-content: center;
}

.quantity-cell :deep(.el-input-number) {
  width: 116px;
}

.remove-btn {
  display: inline-flex;
  width: 28px;
  height: 28px;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: #aaa499;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease;
}

.remove-btn:hover {
  background: #faede5;
  color: #c06d46;
}

.cart-list-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 24px;
  color: #9c978d;
  font-size: 12px;
}

.clear-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 0;
  border: 0;
  background: transparent;
  color: #8b918b;
  cursor: pointer;
  font-size: 12px;
}

.clear-btn:hover {
  color: #b06543;
}

.summary-card {
  position: sticky;
  top: 22px;
  padding: 24px 22px 22px;
}

.summary-card h2 {
  margin: 0 0 20px;
  font-size: 18px;
  font-weight: 700;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 13px;
  color: #8a9089;
  font-size: 13px;
}

.summary-row strong {
  color: #435048;
  font-weight: 500;
}

.summary-row .free {
  color: var(--brand);
}

.summary-total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  margin: 20px 0;
  padding-top: 18px;
  border-top: 1px dashed #e1dacf;
  color: #4b574f;
  font-size: 13px;
}

.summary-total .price {
  font-size: 28px;
}

.checkout-btn {
  width: 100%;
}

.checkout-hint {
  margin: 10px 0 0;
  color: #b56e49;
  font-size: 11px;
  line-height: 1.6;
  text-align: center;
}

.summary-trust {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px 14px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid #f0ebe1;
  color: #9b978d;
  font-size: 11px;
}

.summary-trust span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.summary-trust .el-icon {
  color: #7d9588;
}

@media (max-width: 1020px) {
  .cart-layout {
    grid-template-columns: 1fr;
  }

  .summary-card {
    position: static;
  }
}

@media (max-width: 760px) {
  .cart-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
    margin-bottom: 20px;
  }

  .cart-list-head {
    display: none;
  }

  .cart-row {
    grid-template-columns: 1fr auto;
    gap: 14px 12px;
    padding: 18px 16px;
  }

  .product-cell {
    grid-column: 1 / -1;
  }

  .unit-price {
    display: none;
  }

  .quantity-cell {
    justify-content: flex-start;
  }

  .subtotal {
    text-align: right;
  }

  .subtotal::before {
    margin-right: 4px;
    color: #a19c91;
    content: '小计 ';
    font-family: var(--el-font-family);
    font-size: 11px;
    font-weight: 400;
  }

  .remove-btn {
    position: absolute;
    top: 14px;
    right: 10px;
  }

  .cart-row {
    position: relative;
  }

  .product-cell {
    padding-right: 26px;
  }

  .cart-list-foot {
    padding: 14px 16px;
  }
}

@media (max-width: 440px) {
  .product-image {
    width: 72px;
    height: 72px;
  }
}
</style>
