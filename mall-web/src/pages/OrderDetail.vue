<template>
  <div class="page-shell order-detail-page">
    <div class="container">
      <nav class="crumbs" aria-label="面包屑">
        <router-link to="/">首页</router-link>
        <el-icon><ArrowRight /></el-icon>
        <router-link :to="{ name: 'orders' }">我的订单</router-link>
        <el-icon><ArrowRight /></el-icon>
        <span>订单详情</span>
      </nav>

      <header class="detail-head">
        <div>
          <p class="eyebrow">ORDER DETAIL</p>
          <h1 class="page-title">订单详情</h1>
        </div>
        <router-link class="back-link" :to="{ name: 'orders' }">
          <el-icon><ArrowLeft /></el-icon>
          返回订单列表
        </router-link>
      </header>

      <div v-if="loading" class="detail-loading surface" v-loading="true"></div>

      <div v-else-if="error || !order" class="error-card surface">
        <EmptyPanel
          icon="Tickets"
          title="订单暂时无法查看"
          description="这笔订单可能不存在，或者不属于当前账号。"
        >
          <el-button type="primary" round @click="router.push({ name: 'orders' })">
            返回订单列表
          </el-button>
        </EmptyPanel>
      </div>

      <template v-else>
        <section class="status-banner surface" :class="`status-${order.status}`">
          <div class="status-main">
            <span class="status-icon">
              <el-icon><component :is="statusIcon" /></el-icon>
            </span>
            <div>
              <p class="eyebrow">ORDER STATUS</p>
              <h2>{{ meta.text }}</h2>
              <p>{{ meta.hint }}</p>
            </div>
          </div>
          <div class="status-actions">
            <template v-if="order.status === 'pending_payment'">
              <el-button round @click="cancelOrder">取消订单</el-button>
              <el-button type="primary" size="large" round :loading="paying" @click="payNow">
                <el-icon v-if="!paying" class="el-icon--left"><Wallet /></el-icon>
                立即支付（模拟）
              </el-button>
            </template>
            <template v-else-if="order.status === 'pending_receipt'">
              <el-button
                type="primary"
                size="large"
                round
                :loading="confirming"
                @click="confirmReceipt"
              >
                确认收货
              </el-button>
            </template>
            <template v-else>
              <el-button type="primary" round @click="router.push({ name: 'products' })">
                继续逛逛
              </el-button>
            </template>
          </div>
        </section>

        <section v-if="order.status !== 'cancelled'" class="steps-card surface">
          <el-steps :active="meta.step" finish-status="success" align-center>
            <el-step
              v-for="step in steps"
              :key="step.title"
              :title="step.title"
              :description="step.description"
            />
          </el-steps>
        </section>
        <section v-else class="cancelled-note surface">
          <el-icon><InfoFilled /></el-icon>
          <span>
            订单已于 {{ formatDateTime(order.cancel_time) }} 取消，占用的库存已自动返还。
          </span>
        </section>

        <div class="detail-layout">
          <div class="main-col">
            <section class="items-card surface">
              <div class="card-head">
                <h2>商品清单</h2>
                <span>共 {{ order.item_count }} 件商品</span>
              </div>
              <div class="items-list">
                <component
                  :is="item.product_id ? RouterLink : 'div'"
                  v-for="item in order.items"
                  :key="item.id"
                  class="item-row"
                  v-bind="
                    item.product_id
                      ? { to: { name: 'product', params: { id: item.product_id } } }
                      : {}
                  "
                >
                  <span class="item-image">
                    <img
                      :src="resolveImage(item.product_picture)"
                      :alt="item.product_name"
                      loading="lazy"
                      @error="handleImageError"
                    />
                  </span>
                  <span class="item-info">
                    <strong>{{ item.product_name }}</strong>
                    <small>{{ item.spec || '标准规格' }}</small>
                    <span>¥{{ formatPrice(item.price) }} × {{ item.quantity }}</span>
                  </span>
                  <span class="item-subtotal">¥{{ formatPrice(item.subtotal) }}</span>
                </component>
              </div>
              <div class="items-total">
                <span>商品合计</span>
                <span class="price">
                  <span class="symbol">¥</span>{{ formatPrice(order.total_amount) }}
                </span>
              </div>
            </section>

            <section class="receiver-card surface">
              <div class="card-head">
                <h2>收货信息</h2>
              </div>
              <div class="receiver-grid">
                <div>
                  <span class="label">收货人</span>
                  <strong>{{ order.receiver_name }}</strong>
                </div>
                <div>
                  <span class="label">联系电话</span>
                  <strong>{{ order.receiver_phone }}</strong>
                </div>
                <div class="full">
                  <span class="label">收货地址</span>
                  <strong>{{ order.receiver_address }}</strong>
                </div>
                <div v-if="order.remark" class="full">
                  <span class="label">订单备注</span>
                  <strong>{{ order.remark }}</strong>
                </div>
              </div>
            </section>
          </div>

          <aside class="side-col">
            <section class="order-info surface">
              <div class="card-head">
                <h2>订单信息</h2>
              </div>
              <dl class="info-list">
                <div>
                  <dt>订单编号</dt>
                  <dd>{{ order.order_no }}</dd>
                </div>
                <div>
                  <dt>下单时间</dt>
                  <dd>{{ formatDateTime(order.created_at) }}</dd>
                </div>
                <div v-if="order.payment_time">
                  <dt>支付时间</dt>
                  <dd>{{ formatDateTime(order.payment_time) }}</dd>
                </div>
                <div v-if="order.shipping_time">
                  <dt>发货时间</dt>
                  <dd>{{ formatDateTime(order.shipping_time) }}</dd>
                </div>
                <div v-if="order.complete_time">
                  <dt>完成时间</dt>
                  <dd>{{ formatDateTime(order.complete_time) }}</dd>
                </div>
                <div v-if="order.cancel_time">
                  <dt>取消时间</dt>
                  <dd>{{ formatDateTime(order.cancel_time) }}</dd>
                </div>
                <div>
                  <dt>支付方式</dt>
                  <dd>模拟支付（演示）</dd>
                </div>
                <div>
                  <dt>配送方式</dt>
                  <dd>快递配送 · 免运费</dd>
                </div>
              </dl>
            </section>

            <section class="help-card surface">
              <span class="help-icon"><el-icon><Service /></el-icon></span>
              <div>
                <strong>需要帮助？</strong>
                <p>订单相关问题可以联系客服，或在“我的订单”中查看最新进度。</p>
              </div>
            </section>
          </aside>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import EmptyPanel from '../components/EmptyPanel.vue'
import {
  cancelOrder as cancelOrderApi,
  confirmOrder as confirmOrderApi,
  getOrder,
  payOrder as payOrderApi,
} from '../api'
import {
  ORDER_STATUS_META,
  formatDateTime,
  formatPrice,
  handleImageError,
  resolveImage,
} from '../utils/format'

const route = useRoute()
const router = useRouter()

const order = ref(null)
const loading = ref(true)
const error = ref(false)
const paying = ref(false)
const confirming = ref(false)

const meta = computed(() => {
  if (!order.value) return { text: '', hint: '', step: 0 }
  return ORDER_STATUS_META[order.value.status] || { text: order.value.status, hint: '', step: 0 }
})

const statusIcon = computed(() => {
  const icons = {
    pending_payment: 'Clock',
    pending_shipping: 'Box',
    pending_receipt: 'Van',
    completed: 'CircleCheck',
    cancelled: 'CircleClose',
  }
  return icons[order.value?.status] || 'Tickets'
})

const steps = computed(() => {
  const value = order.value
  return [
    {
      title: '提交订单',
      description: formatDateTime(value?.created_at).slice(0, 16),
    },
    {
      title: '支付成功',
      description: value?.payment_time
        ? formatDateTime(value.payment_time).slice(0, 16)
        : '等待支付',
    },
    {
      title: '商品发货',
      description: value?.shipping_time
        ? formatDateTime(value.shipping_time).slice(0, 16)
        : '等待发货',
    },
    {
      title: '确认收货',
      description: value?.complete_time
        ? formatDateTime(value.complete_time).slice(0, 16)
        : value?.status === 'pending_receipt'
          ? '等待确认'
          : '—',
    },
  ]
})

const loadOrder = async () => {
  loading.value = true
  error.value = false
  try {
    order.value = await getOrder(route.params.id)
  } catch (err) {
    order.value = null
    error.value = true
  } finally {
    loading.value = false
  }
}

const clearPayQuery = () => {
  if (route.query.pay) {
    router.replace({ name: 'orderDetail', params: { id: route.params.id } })
  }
}

const payNow = async () => {
  if (paying.value || !order.value) return
  try {
    await ElMessageBox.confirm(
      `本次支付为课程设计模拟支付，不会产生真实扣款。确认支付 ¥${formatPrice(
        order.value.total_amount
      )} 吗？`,
      '模拟支付',
      {
        confirmButtonText: '确认支付',
        cancelButtonText: '稍后再付',
        type: 'warning',
      }
    )
    paying.value = true
    order.value = await payOrderApi(order.value.id)
    clearPayQuery()
  } catch (err) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  } finally {
    paying.value = false
  }
}

const cancelOrder = async () => {
  if (!order.value) return
  try {
    await ElMessageBox.confirm('确定要取消这笔订单吗？取消后占用的库存会自动返还。', '取消订单', {
      confirmButtonText: '取消订单',
      cancelButtonText: '再想想',
      type: 'warning',
    })
    order.value = await cancelOrderApi(order.value.id)
  } catch (err) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  }
}

const confirmReceipt = async () => {
  if (confirming.value || !order.value) return
  try {
    await ElMessageBox.confirm('确认已经收到商品了吗？确认后订单将完成。', '确认收货', {
      confirmButtonText: '确认收货',
      cancelButtonText: '再等等',
      type: 'success',
    })
    confirming.value = true
    order.value = await confirmOrderApi(order.value.id)
  } catch (err) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  } finally {
    confirming.value = false
  }
}

watch(() => route.params.id, loadOrder, { immediate: true })
</script>

<style scoped>
.crumbs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 20px;
  color: #98958c;
  font-size: 12px;
}

.crumbs a:hover {
  color: var(--brand);
}

.crumbs .el-icon {
  font-size: 10px;
}

.detail-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 24px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding-bottom: 4px;
  border-bottom: 1px solid #c9c2b6;
  color: #59655e;
  font-size: 13px;
}

.back-link:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.detail-loading {
  min-height: 420px;
}

.error-card {
  overflow: hidden;
}

.status-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 26px 28px;
  border: 0;
  background: #f8f3e9;
}

.status-banner.status-pending_receipt {
  background: #edf4ef;
}

.status-banner.status-completed {
  background: #f2f5f3;
}

.status-banner.status-cancelled {
  background: #f6f4f1;
}

.status-main {
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-icon {
  display: inline-flex;
  width: 58px;
  height: 58px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.75);
  color: var(--brand);
  font-size: 26px;
}

.status-main .eyebrow {
  margin-bottom: 4px;
  font-size: 10px;
}

.status-main h2 {
  margin: 0;
  font-size: 24px;
  letter-spacing: -0.02em;
}

.status-main p:last-child {
  margin: 5px 0 0;
  color: #838b84;
  font-size: 12px;
}

.status-actions {
  display: flex;
  flex-shrink: 0;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.status-actions :deep(.el-button) {
  margin: 0;
}

.steps-card {
  margin-top: 18px;
  padding: 26px 20px 20px;
}

.steps-card :deep(.el-step__title) {
  font-size: 13px;
}

.steps-card :deep(.el-step__description) {
  padding: 0 8px;
  font-size: 11px;
}

.cancelled-note {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 18px;
  padding: 14px 18px;
  border-color: #ece4d9;
  background: #fbf8f3;
  color: #8e8c84;
  font-size: 12px;
}

.cancelled-note .el-icon {
  color: #b19e88;
  font-size: 16px;
}

.detail-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 330px;
  gap: 24px;
  align-items: start;
  margin-top: 20px;
}

.main-col,
.side-col {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.items-card,
.receiver-card,
.order-info {
  padding: 24px;
}

.card-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.card-head h2 {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
}

.card-head span {
  color: #9d988e;
  font-size: 12px;
}

.items-list {
  display: flex;
  flex-direction: column;
}

.item-row {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid #f0ebe1;
}

.item-row:hover .item-info strong {
  color: var(--brand);
}

.item-image {
  display: block;
  width: 74px;
  height: 74px;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 12px;
  background: #eee9df;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-info {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 5px;
}

.item-info strong {
  color: #36423b;
  font-size: 14px;
  font-weight: 600;
  transition: color 0.2s ease;
}

.item-info small {
  color: #a19c91;
  font-size: 11px;
}

.item-info span {
  color: #89918a;
  font-size: 11px;
}

.item-subtotal {
  flex-shrink: 0;
  color: #4f5c54;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 14px;
  font-weight: 600;
}

.items-total {
  display: flex;
  align-items: baseline;
  justify-content: flex-end;
  gap: 14px;
  padding-top: 18px;
  color: #8c928b;
  font-size: 12px;
}

.items-total .price {
  font-size: 24px;
}

.receiver-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px 24px;
}

.receiver-grid > div {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 6px;
}

.receiver-grid .full {
  grid-column: 1 / -1;
}

.receiver-grid .label {
  color: #a09b91;
  font-size: 11px;
}

.receiver-grid strong {
  color: #45524a;
  font-size: 13px;
  font-weight: 500;
  line-height: 1.7;
  overflow-wrap: anywhere;
}

.info-list {
  margin: 0;
}

.info-list > div {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 0;
  border-bottom: 1px dashed #eee8dd;
  font-size: 12px;
}

.info-list > div:last-child {
  border-bottom: 0;
}

.info-list dt {
  flex-shrink: 0;
  color: #9b978d;
}

.info-list dd {
  margin: 0;
  color: #4c5951;
  text-align: right;
  overflow-wrap: anywhere;
}

.help-card {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 18px 20px;
  border: 0;
  background: #f7f3eb;
}

.help-icon {
  display: inline-flex;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #fff;
  color: var(--accent);
  font-size: 17px;
}

.help-card strong {
  display: block;
  margin-bottom: 5px;
  font-size: 13px;
}

.help-card p {
  margin: 0;
  color: #8e928a;
  font-size: 11px;
  line-height: 1.7;
}

@media (max-width: 980px) {
  .detail-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .detail-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .status-banner {
    align-items: flex-start;
    flex-direction: column;
    padding: 22px 20px;
  }

  .status-actions {
    width: 100%;
  }

  .steps-card {
    display: none;
  }

  .items-card,
  .receiver-card,
  .order-info {
    padding: 20px 18px;
  }

  .receiver-grid {
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .item-image {
    width: 64px;
    height: 64px;
  }
}
</style>
