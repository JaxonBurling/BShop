<template>
  <div class="page-shell product-page">
    <div class="container">
      <nav class="crumbs" aria-label="面包屑">
        <router-link to="/">首页</router-link>
        <el-icon><ArrowRight /></el-icon>
        <router-link :to="{ name: 'products' }">全部商品</router-link>
        <template v-if="product">
          <el-icon><ArrowRight /></el-icon>
          <router-link
            v-if="product.category?.parent"
            :to="{ name: 'products', query: { category_id: product.category.pid } }"
          >
            {{ product.category.parent.name }}
          </router-link>
          <template v-if="product.category">
            <el-icon v-if="product.category?.parent"><ArrowRight /></el-icon>
            <router-link
              :to="{ name: 'products', query: { category_id: product.category.id } }"
            >
              {{ product.category.name }}
            </router-link>
          </template>
        </template>
      </nav>

      <div v-if="loading" class="loading-box surface" v-loading="true"></div>

      <div v-else-if="error || !product" class="error-box surface">
        <EmptyPanel
          icon="Goods"
          title="商品暂时无法查看"
          description="这件商品可能已下架，或者链接有误。去逛逛其他好物吧。"
        >
          <el-button type="primary" round @click="router.push({ name: 'products' })">
            返回全部商品
          </el-button>
        </EmptyPanel>
      </div>

      <template v-else>
        <div class="detail-grid">
          <section class="gallery">
            <div class="main-image">
              <img
                :src="resolveImage(currentImage)"
                :alt="product.name"
                @error="onMainImageError"
              />
              <span v-if="saving > 0" class="gallery-badge">立省 ¥{{ saving.toFixed(0) }}</span>
              <span v-if="product.stock <= 0" class="gallery-badge sold-out">已售罄</span>
            </div>
            <div v-if="images.length > 1" class="thumbs">
              <button
                v-for="image in images"
                :key="image"
                type="button"
                class="thumb"
                :class="{ active: currentImage === image }"
                @click="currentImage = image"
              >
                <img :src="resolveImage(image)" :alt="product.name" loading="lazy" />
              </button>
            </div>
            <div class="gallery-note">
              <el-icon><Picture /></el-icon>
              <span>图片仅供参考，颜色与细节请以收到的实物为准。</span>
            </div>
          </section>

          <section class="info surface">
            <p class="eyebrow">{{ product.category_name }}</p>
            <h1>{{ product.name }}</h1>
            <p class="subtitle">{{ product.subtitle }}</p>

            <div class="price-panel">
              <div class="price-line">
                <span class="price-label">好物价</span>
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
              <div class="price-meta">
                <span>已售 {{ product.sales }} 件</span>
                <span>{{ product.stock > 0 ? `库存 ${product.stock} 件` : '暂时缺货' }}</span>
                <span>全场包邮</span>
              </div>
            </div>

            <p class="summary line-clamp-3">{{ plainDescription }}</p>

            <div class="spec-rows">
              <div class="spec-row">
                <span class="label">规格</span>
                <span class="value">{{ product.spec || '标准规格' }}</span>
              </div>
              <div class="spec-row">
                <span class="label">服务</span>
                <span class="value service-values">
                  <span>正品保障</span>
                  <span>全场包邮</span>
                  <span>7天无理由退换</span>
                </span>
              </div>
              <div class="spec-row">
                <span class="label">数量</span>
                <span class="value quantity-value">
                  <el-input-number
                    v-model="quantity"
                    :min="1"
                    :max="Math.max(1, product.stock)"
                    :disabled="product.stock <= 0"
                    size="large"
                  />
                  <span class="stock-hint" :class="{ empty: product.stock <= 0 }">
                    {{ product.stock > 0 ? '库存充足，可放心下单' : '暂时缺货，补货中' }}
                  </span>
                </span>
              </div>
            </div>

            <div class="buy-actions">
              <el-button
                type="primary"
                size="large"
                round
                :loading="adding"
                :disabled="product.stock <= 0 || buying"
                @click="addToCart"
              >
                <el-icon v-if="!adding" class="el-icon--left"><ShoppingCart /></el-icon>
                加入购物车
              </el-button>
              <el-button
                class="buy-now-btn"
                size="large"
                round
                :loading="buying"
                :disabled="product.stock <= 0 || adding"
                @click="buyNow"
              >
                立即购买
              </el-button>
            </div>

            <div class="guarantees">
              <div>
                <el-icon><CircleCheck /></el-icon>
                <span><strong>正品保障</strong><small>精选渠道，安心选购</small></span>
              </div>
              <div>
                <el-icon><Van /></el-icon>
                <span><strong>全场包邮</strong><small>下单后尽快为你发货</small></span>
              </div>
              <div>
                <el-icon><Service /></el-icon>
                <span><strong>贴心售后</strong><small>7天无理由退换服务</small></span>
              </div>
            </div>
          </section>
        </div>

        <section class="detail-content surface">
          <div class="detail-header">
            <div>
              <p class="eyebrow">DETAILS</p>
              <h2>关于这件好物</h2>
            </div>
            <span class="detail-no">商品编号 QC-{{ String(product.id).padStart(4, '0') }}</span>
          </div>
          <div class="detail-body">
            <p v-for="(paragraph, index) in paragraphs" :key="index">
              {{ paragraph }}
            </p>
            <div v-if="product.picture" class="detail-image">
              <img
                :src="resolveImage(product.picture)"
                :alt="product.name"
                loading="lazy"
                @error="onMainImageError"
              />
            </div>
            <div class="detail-tips">
              <h3>购买须知</h3>
              <ul>
                <li>本站为电商系统课程设计作品，下单后的支付环节为模拟支付，不会产生真实扣款。</li>
                <li>订单提交后将为你锁定库存；待支付订单可在“我的订单”中取消并自动返还库存。</li>
                <li>支付成功后，管理员会在后台完成发货，你可以在订单详情中确认收货。</li>
                <li>商品图片来自 Unsplash，仅用于课程演示与学习交流。</li>
              </ul>
            </div>
          </div>
        </section>

        <section v-if="product.related?.length" class="related">
          <div class="section-head">
            <div>
              <p class="eyebrow">YOU MAY ALSO LIKE</p>
              <h2>同类好物推荐</h2>
            </div>
          </div>
          <div class="related-grid">
            <ProductCard
              v-for="item in product.related"
              :key="item.id"
              :product="item"
            />
          </div>
        </section>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import ProductCard from '../components/ProductCard.vue'
import EmptyPanel from '../components/EmptyPanel.vue'
import { getProduct } from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import {
  formatPrice,
  handleImageError,
  resolveImage,
} from '../utils/format'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const product = ref(null)
const loading = ref(true)
const error = ref(false)
const quantity = ref(1)
const currentImage = ref('')
const adding = ref(false)
const buying = ref(false)

const images = computed(() => {
  if (!product.value) return []
  const list = [product.value.picture, ...(product.value.album || [])]
  return [...new Set(list.filter(Boolean))]
})

const saving = computed(() => {
  if (!product.value) return 0
  const original = Number(product.value.original_price)
  const price = Number(product.value.price)
  return Number.isFinite(original) && original > price ? original - price : 0
})

const paragraphs = computed(() => {
  const text = product.value?.description || ''
  return text
    .split(/\n+/)
    .map((item) => item.trim())
    .filter(Boolean)
})

const plainDescription = computed(() => paragraphs.value[0] || product.value?.subtitle || '')

const onMainImageError = (event) => {
  handleImageError(event)
}

const loadProduct = async () => {
  loading.value = true
  error.value = false
  try {
    const data = await getProduct(route.params.id)
    product.value = data
    quantity.value = 1
    currentImage.value = data.picture || data.album?.[0] || ''
  } catch (err) {
    product.value = null
    error.value = true
  } finally {
    loading.value = false
  }
}

const goLogin = (redirect) => {
  ElMessage.warning('请先登录后再继续')
  router.push({ name: 'login', query: { redirect } })
}

const addToCart = async () => {
  if (!product.value || product.value.stock <= 0) return
  if (!userStore.isLoggedIn) {
    goLogin(route.fullPath)
    return
  }
  if (adding.value) return
  adding.value = true
  try {
    await cartStore.addItem(product.value.id, quantity.value)
  } catch (err) {
    // Message is handled by the global request interceptor.
  } finally {
    adding.value = false
  }
}

const buyNow = () => {
  if (!product.value || product.value.stock <= 0) return
  const target = {
    name: 'checkout',
    query: { buy_now: product.value.id, qty: quantity.value },
  }
  if (!userStore.isLoggedIn) {
    goLogin(router.resolve(target).fullPath)
    return
  }
  router.push(target)
}

watch(() => route.params.id, loadProduct, { immediate: true })
</script>

<style scoped>
.crumbs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 22px;
  color: #98958c;
  font-size: 12px;
}

.crumbs a:hover {
  color: var(--brand);
}

.crumbs .el-icon {
  font-size: 10px;
}

.loading-box {
  min-height: 520px;
}

.error-box {
  overflow: hidden;
}

.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.94fr) minmax(0, 1.06fr);
  gap: 34px;
  align-items: start;
}

.gallery {
  min-width: 0;
}

.main-image {
  position: relative;
  overflow: hidden;
  aspect-ratio: 1 / 1;
  border-radius: 22px;
  background: #efeae0;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.gallery-badge {
  position: absolute;
  top: 18px;
  left: 18px;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--accent);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
}

.gallery-badge.sold-out {
  background: #7a7a72;
}

.thumbs {
  display: flex;
  gap: 10px;
  margin-top: 14px;
  overflow-x: auto;
}

.thumb {
  width: 78px;
  height: 78px;
  flex-shrink: 0;
  padding: 0;
  overflow: hidden;
  border: 2px solid transparent;
  border-radius: 12px;
  background: #eee9df;
  cursor: pointer;
  transition: border-color 0.2s ease;
}

.thumb.active {
  border-color: var(--brand);
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.gallery-note {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 18px;
  color: #a09b90;
  font-size: 11px;
}

.gallery-note .el-icon {
  color: #b0aa9e;
  font-size: 14px;
}

.info {
  padding: 30px 32px 28px;
}

.info .eyebrow {
  margin-bottom: 10px;
}

.info h1 {
  margin: 0;
  font-size: clamp(25px, 2.7vw, 36px);
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.3;
}

.info .subtitle {
  margin: 10px 0 0;
  color: #7c837c;
  font-size: 14px;
  line-height: 1.7;
}

.price-panel {
  margin: 22px 0 20px;
  padding: 18px 20px;
  border-radius: 14px;
  background: #f8f3e9;
}

.price-line {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px;
}

.price-label {
  margin-right: 8px;
  color: #a07e61;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.08em;
}

.price-line .price {
  font-size: 32px;
  line-height: 1;
}

.price-line .price-original {
  margin-left: 4px;
}

.price-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  margin-top: 12px;
  color: #969083;
  font-size: 12px;
}

.summary {
  margin: 0 0 22px;
  color: #606b64;
  font-size: 13px;
  line-height: 1.9;
  white-space: pre-line;
}

.spec-rows {
  padding: 2px 0 4px;
  border-top: 1px solid #f0ebe1;
  border-bottom: 1px solid #f0ebe1;
}

.spec-row {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 14px 0;
}

.spec-row .label {
  width: 44px;
  flex-shrink: 0;
  color: #9a958b;
  font-size: 12px;
  line-height: 1.7;
}

.spec-row .value {
  min-width: 0;
  flex: 1;
  color: #3e4a43;
  font-size: 13px;
  line-height: 1.7;
}

.service-values {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  color: #64726a;
}

.service-values span::before {
  margin-right: 5px;
  color: var(--brand);
  content: '·';
}

.quantity-value {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 16px;
}

.quantity-value :deep(.el-input-number) {
  width: 140px;
}

.stock-hint {
  color: #7d8c81;
  font-size: 12px;
}

.stock-hint.empty {
  color: #b06a4f;
}

.buy-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 24px;
}

.buy-actions :deep(.el-button--large) {
  height: 48px;
  flex: 1;
  min-width: 150px;
  margin: 0;
  font-size: 14px;
}

.buy-now-btn {
  background: #1f2a24;
  border-color: #1f2a24;
  color: #fff;
}

.buy-now-btn:hover,
.buy-now-btn:focus {
  background: #324239;
  border-color: #324239;
  color: #fff;
}

.guarantees {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px dashed #e9e3d8;
}

.guarantees > div {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  min-width: 0;
}

.guarantees .el-icon {
  flex-shrink: 0;
  margin-top: 2px;
  color: var(--brand);
  font-size: 17px;
}

.guarantees span {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.guarantees strong {
  color: #46534b;
  font-size: 12px;
  font-weight: 600;
}

.guarantees small {
  color: #a09a8f;
  font-size: 10px;
  line-height: 1.5;
}

.detail-content {
  margin-top: 40px;
  padding: 34px 38px 38px;
}

.detail-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  padding-bottom: 22px;
  border-bottom: 1px solid #eee8dd;
}

.detail-header .eyebrow {
  margin-bottom: 7px;
}

.detail-header h2 {
  margin: 0;
  font-size: clamp(23px, 2.4vw, 30px);
  letter-spacing: -0.02em;
}

.detail-no {
  flex-shrink: 0;
  color: #aaa497;
  font-size: 11px;
  letter-spacing: 0.06em;
}

.detail-body {
  padding-top: 24px;
}

.detail-body > p {
  margin: 0 0 16px;
  color: #505c55;
  font-size: 14px;
  line-height: 2;
}

.detail-image {
  margin: 26px 0 28px;
  overflow: hidden;
  max-height: 520px;
  border-radius: 18px;
  background: #f0ebe1;
}

.detail-image img {
  width: 100%;
  height: 100%;
  max-height: 520px;
  object-fit: cover;
}

.detail-tips {
  margin-top: 28px;
  padding: 22px 24px;
  border-radius: 14px;
  background: #f7f4ee;
}

.detail-tips h3 {
  margin: 0 0 10px;
  font-size: 14px;
  font-weight: 600;
}

.detail-tips ul {
  margin: 0;
  padding-left: 18px;
  color: #7c827b;
  font-size: 12px;
  line-height: 1.9;
}

.detail-tips li {
  margin-bottom: 4px;
}

.related {
  margin-top: 54px;
}

.related-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 20px;
}

@media (max-width: 980px) {
  .detail-grid {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .gallery {
    max-width: 620px;
    margin: 0 auto;
    width: 100%;
  }

  .related-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .info {
    padding: 24px 20px 22px;
  }

  .detail-content {
    margin-top: 28px;
    padding: 24px 20px 26px;
  }

  .detail-header {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .guarantees {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .buy-actions :deep(.el-button--large) {
    flex-basis: 100%;
  }

  .related {
    margin-top: 42px;
  }

  .related-grid {
    gap: 12px;
  }
}
</style>
