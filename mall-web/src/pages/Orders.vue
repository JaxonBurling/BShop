<template>
  <div class="page-shell orders-page">
    <div class="container">
      <header class="orders-head">
        <div>
          <p class="eyebrow">MY ORDERS</p>
          <h1 class="page-title">我的订单</h1>
          <p class="page-desc">每一笔订单的进度，都可以在这里随时查看。</p>
        </div>
        <router-link class="continue-link" :to="{ name: 'products' }">
          <el-icon><ArrowLeft /></el-icon>
          继续逛逛
        </router-link>
      </header>

      <div class="status-tabs" role="tablist" aria-label="订单状态">
        <button
          v-for="tab in statusTabs"
          :key="tab.value"
          type="button"
          class="status-tab"
          :class="{ active: activeStatus === tab.value }"
          @click="setStatus(tab.value)"
        >
          {{ tab.label }}
          <span v-if="summaryLoaded" class="tab-count">{{ tabCount(tab.value) }}</span>
        </button>
      </div>

      <div v-loading="loading" class="order-area">
        <div v-if="!loading && orders.length === 0" class="empty-card surface">
          <EmptyPanel
            icon="Tickets"
            :title="activeStatus ? '这个状态下暂时没有订单' : '还没有订单'"
            description="挑几件喜欢的日常好物，开启你的第一笔订单吧。"
          >
            <el-button
              v-if="activeStatus"
              round
              @click="setStatus('')"
            >
              查看全部订单
            </el-button>
            <el-button
              type="primary"
              round
              @click="router.push({ name: 'products' })"
            >
              去挑选好物
            </el-button>
          </EmptyPanel>
        </div>

        <div v-else-if="!loading" class="order-list">
          <article v-for="order in orders" :key="order.id" class="order-card surface">
            <header class="order-head">
              <div class="order-meta">
                <span class="order-date">{{ formatDateTime(order.created_at).slice(0, 16) }}</span>
                <span class="order-divider"></span>
                <span>订单号 {{ order.order_no }}</span>
              </div>
              <el-tag :type="orderStatusType(order.status)" round effect="light">
                {{ order.status_text }}
              </el-tag>
            </header>

            <div class="order-body">
              <div class="order-items">
                <component
                  :is="item.product_id ? RouterLink : 'div'"
                  v-for="item in order.items"
                  :key="item.id"
                  class="order-item"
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
                    <strong class="line-clamp-1">{{ item.product_name }}</strong>
                    <small class="line-clamp-1">{{ item.spec }}</small>
                    <span>¥{{ formatPrice(item.price) }} × {{ item.quantity }}</span>
                  </span>
                  <span class="item-subtotal">¥{{ formatPrice(item.subtotal) }}</span>
                </component>
              </div>

              <div class="order-total">
                <span>共 {{ order.item_count }} 件商品</span>
                <div>
                  <span>实付</span>
                  <span class="price">
                    <span class="symbol">¥</span>{{ formatPrice(order.total_amount) }}
                  </span>
                </div>
              </div>
            </div>

            <footer class="order-foot">
              <span class="order-hint">{{ orderStatusHint(order.status) }}</span>
              <div class="order-actions">
                <template v-if="order.status === 'pending_payment'">
                  <el-button round @click="cancelOrder(order)">取消订单</el-button>
                  <el-button type="primary" round @click="goPay(order)">去支付</el-button>
                </template>
                <template v-else-if="order.status === 'pending_receipt'">
                  <el-button type="primary" round @click="confirmReceipt(order)">
                    确认收货
                  </el-button>
                </template>
                <router-link
                  class="detail-link"
                  :to="{ name: 'orderDetail', params: { id: order.id } }"
                >
                  查看详情
                  <el-icon><ArrowRight /></el-icon>
                </router-link>
              </div>
            </footer>
          </article>
        </div>

        <div v-if="total > pagesize" class="pager">
          <el-pagination
            background
            layout="prev, pager, next"
            :total="total"
            :page-size="pagesize"
            :current-page="page"
            @current-change="onPageChange"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import EmptyPanel from '../components/EmptyPanel.vue'
import {
  cancelOrder as cancelOrderApi,
  confirmOrder as confirmOrderApi,
  getOrders,
  getOrderSummary,
} from '../api'
import {
  ORDER_STATUS_META,
  formatDateTime,
  formatPrice,
  handleImageError,
  orderStatusType,
  resolveImage,
} from '../utils/format'

const route = useRoute()
const router = useRouter()

const orders = ref([])
const total = ref(0)
const loading = ref(true)
const summary = ref({})
const summaryLoaded = ref(false)
const pagesize = 5

const statusTabs = [
  { value: '', label: '全部' },
  { value: 'pending_payment', label: '待支付' },
  { value: 'pending_shipping', label: '待发货' },
  { value: 'pending_receipt', label: '待收货' },
  { value: 'completed', label: '已完成' },
  { value: 'cancelled', label: '已取消' },
]

const activeStatus = computed(() => {
  const value = route.query.status
  return typeof value === 'string' && value in ORDER_STATUS_META ? value : ''
})

const page = computed(() => {
  const value = Number.parseInt(route.query.page, 10)
  return Number.isFinite(value) && value > 0 ? value : 1
})

const tabCount = (status) => {
  if (status === '') return summary.value.total ?? 0
  return summary.value[status] ?? 0
}

const orderStatusHint = (status) => ORDER_STATUS_META[status]?.hint || ''

const loadOrders = async () => {
  loading.value = true
  try {
    const params = { page: page.value, pagesize }
    if (activeStatus.value) params.status = activeStatus.value
    const data = await getOrders(params)
    orders.value = data.list || []
    total.value = data.total || 0
  } catch (error) {
    orders.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const loadSummary = async () => {
  try {
    summary.value = await getOrderSummary()
    summaryLoaded.value = true
  } catch (error) {
    summaryLoaded.value = false
  }
}

const refreshAll = async () => {
  await Promise.all([loadOrders(), loadSummary()])
}

const setStatus = (status) => {
  router.push({
    name: 'orders',
    query: status ? { status } : {},
  })
}

const onPageChange = (nextPage) => {
  router.push({
    name: 'orders',
    query: {
      ...(activeStatus.value ? { status: activeStatus.value } : {}),
      ...(nextPage > 1 ? { page: String(nextPage) } : {}),
    },
  })
}

const goPay = (order) => {
  router.push({
    name: 'orderDetail',
    params: { id: order.id },
    query: { pay: '1' },
  })
}

const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消订单 ${order.order_no} 吗？取消后库存会自动返还。`,
      '取消订单',
      {
        confirmButtonText: '取消订单',
        cancelButtonText: '再想想',
        type: 'warning',
      }
    )
    await cancelOrderApi(order.id)
    await refreshAll()
  } catch (error) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  }
}

const confirmReceipt = async (order) => {
  try {
    await ElMessageBox.confirm(
      `确认已经收到订单 ${order.order_no} 的商品了吗？`,
      '确认收货',
      {
        confirmButtonText: '确认收货',
        cancelButtonText: '再等等',
        type: 'success',
      }
    )
    await confirmOrderApi(order.id)
    await refreshAll()
  } catch (error) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  }
}

watch(
  () => route.fullPath,
  () => {
    loadOrders()
  },
  { immediate: true }
)

onMounted(loadSummary)
</script>

<style scoped>
.orders-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 24px;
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

.status-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 22px;
  overflow-x: auto;
  padding-bottom: 2px;
}

.status-tab {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  gap: 6px;
  padding: 9px 16px;
  border: 1px solid transparent;
  border-radius: 999px;
  background: transparent;
  color: #68736c;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s ease;
}

.status-tab:hover {
  color: var(--brand);
}

.status-tab.active {
  border-color: #e9e2d6;
  background: #fff;
  box-shadow: 0 8px 20px rgba(31, 42, 36, 0.05);
  color: var(--brand);
  font-weight: 600;
}

.tab-count {
  display: inline-flex;
  min-width: 18px;
  height: 18px;
  align-items: center;
  justify-content: center;
  padding: 0 5px;
  border-radius: 999px;
  background: rgba(31, 92, 74, 0.08);
  color: inherit;
  font-size: 10px;
  font-weight: 500;
}

.order-area {
  min-height: 240px;
}

.empty-card {
  overflow: hidden;
}

.order-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.order-card {
  overflow: hidden;
}

.order-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 24px;
  border-bottom: 1px solid #f0ebe1;
  background: #faf8f3;
}

.order-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  color: #8f958e;
  font-size: 12px;
}

.order-date {
  color: #4e5b53;
  font-weight: 500;
}

.order-divider {
  width: 1px;
  height: 11px;
  background: #d9d2c6;
}

.order-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 180px;
  gap: 24px;
  padding: 18px 24px;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.order-item:hover .item-info strong {
  color: var(--brand);
}

.item-image {
  display: block;
  width: 66px;
  height: 66px;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 11px;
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
  gap: 4px;
}

.item-info strong {
  color: #36423b;
  font-size: 13px;
  font-weight: 600;
  transition: color 0.2s ease;
}

.item-info small {
  color: #a29d92;
  font-size: 11px;
}

.item-info span {
  color: #8d958e;
  font-size: 11px;
}

.item-subtotal {
  flex-shrink: 0;
  color: #54615a;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 13px;
}

.order-total {
  display: flex;
  align-items: flex-end;
  flex-direction: column;
  justify-content: center;
  gap: 8px;
  padding-left: 22px;
  border-left: 1px dashed #ebe4d9;
  color: #9b978d;
  font-size: 12px;
  text-align: right;
}

.order-total > div {
  display: flex;
  align-items: baseline;
  gap: 6px;
  color: #56635b;
}

.order-total .price {
  font-size: 22px;
}

.order-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 24px;
  border-top: 1px solid #f0ebe1;
}

.order-hint {
  color: #9c978d;
  font-size: 12px;
}

.order-actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 10px;
}

.order-actions :deep(.el-button) {
  margin: 0;
}

.detail-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-left: 4px;
  color: #6e7a72;
  font-size: 12px;
  white-space: nowrap;
  transition: color 0.2s ease;
}

.detail-link:hover {
  color: var(--brand);
}

.pager {
  display: flex;
  justify-content: center;
  padding: 32px 0 4px;
}

@media (max-width: 800px) {
  .orders-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .order-body {
    grid-template-columns: 1fr;
    gap: 14px;
    padding: 16px;
  }

  .order-total {
    align-items: center;
    flex-direction: row;
    justify-content: space-between;
    padding: 14px 0 0;
    border-top: 1px dashed #ebe4d9;
    border-left: 0;
    text-align: left;
  }

  .order-head,
  .order-foot {
    padding-right: 16px;
    padding-left: 16px;
  }

  .order-foot {
    align-items: flex-start;
    flex-direction: column;
  }

  .order-actions {
    flex-wrap: wrap;
    width: 100%;
  }

  .detail-link {
    margin-left: auto;
  }
}

@media (max-width: 440px) {
  .order-item {
    align-items: flex-start;
  }

  .item-subtotal {
    display: none;
  }

  .order-meta {
    gap: 6px 8px;
    font-size: 11px;
  }
}
</style>
