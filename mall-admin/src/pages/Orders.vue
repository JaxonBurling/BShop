<template>
  <div class="admin-page">
    <div class="page-top">
      <div>
        <h2>订单管理</h2>
        <p>查看全部订单，跟进待发货订单，并处理未支付订单的取消操作。</p>
      </div>
      <el-button size="large" :loading="loading" @click="loadOrders">
        <el-icon class="el-icon--left"><Refresh /></el-icon>刷新订单
      </el-button>
    </div>

    <div class="panel table-panel">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input
            v-model.trim="filters.keyword"
            class="keyword-input"
            placeholder="搜索订单号 / 收货人 / 会员"
            clearable
            @keyup.enter="applySearch"
            @clear="applySearch"
          >
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-select v-model="filters.status" placeholder="全部状态" @change="applySearch">
            <el-option label="全部状态" value="" />
            <el-option
              v-for="(meta, key) in ORDER_STATUS_META"
              :key="key"
              :label="meta.text"
              :value="key"
            />
          </el-select>
          <el-button @click="applySearch">
            <el-icon class="el-icon--left"><Search /></el-icon>查询
          </el-button>
          <el-button @click="resetFilters">重置</el-button>
        </div>
        <div class="toolbar-right">
          <span class="order-count">共 {{ total }} 笔订单</span>
        </div>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="orders" empty-text="暂无符合条件的订单">
          <el-table-column label="订单号 / 下单时间" min-width="190">
            <template #default="{ row }">
              <div class="order-no-cell">
                <strong>{{ row.order_no }}</strong>
                <small>{{ formatDateTime(row.created_at) }}</small>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="会员" width="160">
            <template #default="{ row }">
              <div class="member-cell">
                <span class="member-avatar">{{ (row.user?.nickname || row.user?.username || '会').slice(0, 1) }}</span>
                <div>
                  <strong>{{ row.user?.nickname || row.user?.username || '已注销会员' }}</strong>
                  <small v-if="row.user">@{{ row.user.username }}</small>
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="商品" min-width="240">
            <template #default="{ row }">
              <div class="order-goods-cell">
                <span class="goods-count">{{ row.item_count }} 件</span>
                <span class="line-clamp-1">{{ row.items[0]?.product_name || '—' }}</span>
                <small v-if="row.items.length > 1">共 {{ row.items.length }} 种商品</small>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="金额" width="110">
            <template #default="{ row }">
              <span class="price-text">¥{{ formatPrice(row.total_amount) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="orderStatusType(row.status)" effect="light" round>
                {{ orderStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="openDetail(row)">查看</el-button>
              <el-button
                v-if="row.status === 'pending_shipping'"
                link
                type="success"
                :loading="row._shipping"
                @click="shipRow(row)"
              >
                发货
              </el-button>
              <el-button
                v-if="row.status === 'pending_payment'"
                link
                type="danger"
                @click="cancelRow(row)"
              >
                取消订单
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="pager-row">
        <span class="total-text">共 {{ total }} 笔订单</span>
        <el-pagination
          v-model:current-page="page"
          background
          layout="prev, pager, next"
          :total="total"
          :page-size="pagesize"
          @current-change="loadOrders"
        />
      </div>
    </div>

    <el-dialog
      v-model="detailVisible"
      title="订单详情"
      width="min(780px, 94vw)"
      top="5vh"
      :close-on-click-modal="false"
    >
      <div v-loading="detailLoading" class="order-detail">
        <template v-if="detail">
          <div class="detail-head">
            <div>
              <span class="detail-label">订单号</span>
              <strong class="detail-order-no">{{ detail.order_no }}</strong>
            </div>
            <el-tag :type="orderStatusType(detail.status)" effect="light" round size="large">
              {{ detail.status_text }}
            </el-tag>
          </div>

          <el-descriptions :column="2" border class="detail-desc">
            <el-descriptions-item label="下单会员">
              {{ detail.user?.nickname || detail.user?.username || '—' }}
              <span v-if="detail.user" class="username">@{{ detail.user.username }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="下单时间">
              {{ formatDateTime(detail.created_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="收货人">
              {{ detail.receiver_name }} · {{ detail.receiver_phone }}
            </el-descriptions-item>
            <el-descriptions-item label="订单金额">
              <span class="price-text">¥{{ formatPrice(detail.total_amount) }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="收货地址" :span="2">
              {{ detail.receiver_address }}
            </el-descriptions-item>
            <el-descriptions-item v-if="detail.remark" label="订单备注" :span="2">
              {{ detail.remark }}
            </el-descriptions-item>
            <el-descriptions-item v-if="detail.payment_time" label="支付时间">
              {{ formatDateTime(detail.payment_time) }}
            </el-descriptions-item>
            <el-descriptions-item v-if="detail.shipping_time" label="发货时间">
              {{ formatDateTime(detail.shipping_time) }}
            </el-descriptions-item>
            <el-descriptions-item v-if="detail.complete_time" label="完成时间">
              {{ formatDateTime(detail.complete_time) }}
            </el-descriptions-item>
            <el-descriptions-item v-if="detail.cancel_time" label="取消时间">
              {{ formatDateTime(detail.cancel_time) }}
            </el-descriptions-item>
          </el-descriptions>

          <h4 class="detail-section-title">商品清单</h4>
          <div class="detail-items">
            <div v-for="item in detail.items" :key="item.id" class="detail-item">
              <img
                :src="resolveImage(item.product_picture)"
                :alt="item.product_name"
                @error="handleImageError"
              />
              <div class="detail-item-info">
                <strong>{{ item.product_name }}</strong>
                <small>{{ item.spec || '标准规格' }}</small>
                <span>¥{{ formatPrice(item.price) }} × {{ item.quantity }}</span>
              </div>
              <span class="detail-item-subtotal">¥{{ formatPrice(item.subtotal) }}</span>
            </div>
          </div>

          <div class="detail-total">
            <span>订单合计</span>
            <span class="price-text">¥{{ formatPrice(detail.total_amount) }}</span>
          </div>

          <div
            v-if="['pending_payment', 'pending_shipping'].includes(detail.status)"
            class="detail-actions"
          >
            <el-button
              v-if="detail.status === 'pending_payment'"
              @click="cancelRow(detail)"
            >
              取消订单
            </el-button>
            <el-button
              v-if="detail.status === 'pending_shipping'"
              type="primary"
              :loading="detailSubmitting"
              @click="shipRow(detail)"
            >
              <el-icon v-if="!detailSubmitting" class="el-icon--left"><Van /></el-icon>
              确认发货
            </el-button>
          </div>
        </template>
        <el-empty v-else-if="!detailLoading" description="暂无订单信息" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  cancelOrder,
  getOrder,
  getOrderList,
  shipOrder,
} from '../api'
import {
  ORDER_STATUS_META,
  formatDateTime,
  formatPrice,
  handleImageError,
  orderStatusText,
  orderStatusType,
  resolveImage,
} from '../utils/format'
import { useRoute } from 'vue-router'

const route = useRoute()

const orders = ref([])
const total = ref(0)
const page = ref(1)
const pagesize = 8
const loading = ref(false)

const filters = reactive({
  keyword: '',
  status: '',
})

const detailVisible = ref(false)
const detailLoading = ref(false)
const detailSubmitting = ref(false)
const detail = ref(null)

const loadOrders = async () => {
  loading.value = true
  try {
    const params = { page: page.value, pagesize }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.status) params.status = filters.status
    const data = await getOrderList(params)
    orders.value = (data.list || []).map((item) => ({ ...item, _shipping: false }))
    total.value = data.total || 0
  } catch (error) {
    orders.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const applySearch = () => {
  page.value = 1
  loadOrders()
}

const resetFilters = () => {
  filters.keyword = ''
  filters.status = ''
  page.value = 1
  loadOrders()
}

const loadDetail = async (id) => {
  detailLoading.value = true
  try {
    detail.value = await getOrder({ id })
  } catch (error) {
    detail.value = null
  } finally {
    detailLoading.value = false
  }
}

const openDetail = async (row) => {
  detailVisible.value = true
  detail.value = null
  await loadDetail(row.id)
}

const refreshAfterAction = async (id) => {
  await loadOrders()
  if (detailVisible.value && detail.value?.id === id) {
    await loadDetail(id)
  }
}

const shipRow = async (row) => {
  if (row._shipping || detailSubmitting.value) return
  try {
    await ElMessageBox.confirm(
      `确定为订单 ${row.order_no} 发货吗？发货后订单状态将变为“待收货”。`,
      '确认发货',
      {
        confirmButtonText: '确认发货',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
  } catch (error) {
    return
  }

  row._shipping = true
  detailSubmitting.value = true
  try {
    await shipOrder({ id: row.id })
    await refreshAfterAction(row.id)
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    row._shipping = false
    detailSubmitting.value = false
  }
}

const cancelRow = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消订单 ${row.order_no} 吗？取消后占用的库存会自动返还给商品。`,
      '取消订单',
      {
        confirmButtonText: '取消订单',
        cancelButtonText: '再想想',
        type: 'warning',
      }
    )
  } catch (error) {
    return
  }
  try {
    await cancelOrder({ id: row.id })
    await refreshAfterAction(row.id)
  } catch (error) {
    // The request interceptor already reports the error.
  }
}

onMounted(() => {
  const keyword = route.query.keyword
  const status = route.query.status
  if (typeof keyword === 'string') filters.keyword = keyword
  if (typeof status === 'string' && ORDER_STATUS_META[status]) filters.status = status
  loadOrders()
})
</script>

<style scoped>
.order-count {
  color: #969184;
  font-size: 12px;
}

.order-no-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.order-no-cell strong {
  color: #35413a;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.order-no-cell small {
  color: #a29d92;
  font-size: 11px;
}

.member-cell {
  display: flex;
  align-items: center;
  gap: 9px;
}

.member-avatar {
  display: inline-flex;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 12px;
  font-weight: 700;
}

.member-cell div {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.member-cell strong {
  color: #3f4b44;
  font-size: 12px;
  font-weight: 600;
}

.member-cell small {
  color: #a29d92;
  font-size: 11px;
}

.order-goods-cell {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 8px;
  color: #4c5851;
  font-size: 12px;
}

.goods-count {
  padding: 2px 8px;
  border-radius: 999px;
  background: #f5f0e6;
  color: #9a7a58;
  font-size: 10px;
}

.order-goods-cell small {
  width: 100%;
  color: #a29d92;
  font-size: 10px;
}

.order-detail {
  min-height: 220px;
}

.detail-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.detail-head > div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.detail-label {
  color: #a29d92;
  font-size: 11px;
}

.detail-order-no {
  color: #2f3c35;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 16px;
  letter-spacing: 0.01em;
}

.detail-desc :deep(.el-descriptions__label) {
  width: 92px;
  color: #8e948d;
  font-size: 12px;
  font-weight: 500;
}

.detail-desc :deep(.el-descriptions__content) {
  color: #3f4c44;
  font-size: 12px;
}

.username {
  margin-left: 5px;
  color: #a29d92;
}

.detail-section-title {
  margin: 22px 0 12px;
  font-size: 13px;
  font-weight: 700;
}

.detail-items {
  display: flex;
  flex-direction: column;
  border-top: 1px solid #f0ebe2;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f0ebe2;
}

.detail-item img {
  width: 54px;
  height: 54px;
  flex-shrink: 0;
  border-radius: 9px;
  background: #f2ede4;
  object-fit: cover;
}

.detail-item-info {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}

.detail-item-info strong {
  color: #3d4a42;
  font-size: 12px;
  font-weight: 600;
}

.detail-item-info small {
  color: #a29d92;
  font-size: 11px;
}

.detail-item-info span {
  color: #8b938c;
  font-size: 11px;
}

.detail-item-subtotal {
  flex-shrink: 0;
  color: #4b584f;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 13px;
  font-weight: 600;
}

.detail-total {
  display: flex;
  align-items: baseline;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 14px;
  color: #8b918a;
  font-size: 12px;
}

.detail-total .price-text {
  font-size: 22px;
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid #f0ebe2;
}

.detail-actions .el-button {
  margin: 0;
}
</style>
