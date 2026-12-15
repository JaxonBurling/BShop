<template>
  <div class="admin-page dashboard-page">
    <div v-if="loading && !loaded" v-loading="true" class="dashboard-loading panel"></div>

    <div v-else-if="error" class="panel error-panel">
      <el-result
        icon="warning"
        title="数据加载失败"
        sub-title="请确认后端服务已启动，或者点击下方按钮重试。"
      >
        <template #extra>
          <el-button type="primary" @click="loadDashboard">重新加载</el-button>
        </template>
      </el-result>
    </div>

    <template v-else-if="loaded">
      <section class="welcome-band">
        <div class="welcome-copy">
          <p class="eyebrow">OVERVIEW · 数据概览</p>
          <h2>{{ greeting }}，{{ adminStore.displayName }}</h2>
          <p class="welcome-desc">
            最近一次登录：{{ adminStore.admin.last_login_at || '首次登录' }}
            <template v-if="adminStore.admin.last_login_ip">
              · {{ adminStore.admin.last_login_ip }}
            </template>
          </p>
          <div class="welcome-links">
            <router-link
              class="welcome-link primary"
              :to="{ name: 'orders', query: { status: 'pending_shipping' } }"
            >
              <el-icon><Van /></el-icon>
              待发货订单
              <strong>{{ stats.pending_shipping_count }}</strong>
            </router-link>
            <router-link
              class="welcome-link"
              :to="{ name: 'orders', query: { status: 'pending_payment' } }"
            >
              待支付 {{ stats.pending_payment_count }}
            </router-link>
            <router-link class="welcome-link" :to="{ name: 'goods' }">管理商品</router-link>
            <router-link class="welcome-link" :to="{ name: 'category' }">维护分类</router-link>
          </div>
        </div>

        <div class="welcome-visual">
          <span class="visual-avatar">
            <img
              v-if="adminStore.avatar"
              :src="resolveImage(adminStore.avatar)"
              :alt="adminStore.displayName"
              @error="handleImageError"
            />
            <span v-else>{{ adminInitial }}</span>
          </span>
          <div class="visual-meta">
            <span>管理员账号</span>
            <strong>{{ adminStore.displayName }}</strong>
            <small>晴川优品 · 运营后台</small>
          </div>
        </div>
      </section>

      <section class="stats-grid">
        <article
          v-for="card in statCards"
          :key="card.key"
          class="stat-card panel"
          :class="card.tone"
        >
          <span class="stat-icon">
            <el-icon><component :is="card.icon" /></el-icon>
          </span>
          <div class="stat-content">
            <span class="stat-label">{{ card.label }}</span>
            <strong class="stat-value">{{ card.value }}</strong>
            <small>{{ card.hint }}</small>
          </div>
        </article>
      </section>

      <section class="charts-grid">
        <article class="panel chart-panel">
          <header class="chart-head">
            <div>
              <h3>近12个月销售额</h3>
              <p>按已支付订单金额统计（含待发货、待收货与已完成）</p>
            </div>
            <span class="chart-total">累计 {{ formatCurrency(stats.sales_amount) }}</span>
          </header>
          <div ref="salesChartRef" class="chart-canvas"></div>
        </article>

        <article class="panel chart-panel">
          <header class="chart-head">
            <div>
              <h3>近12个月订单数量</h3>
              <p>按下单时间统计，包含全部订单状态</p>
            </div>
            <span class="chart-total">{{ stats.order_count }} 笔订单</span>
          </header>
          <div ref="orderChartRef" class="chart-canvas"></div>
        </article>
      </section>

      <section class="panel recent-panel">
        <header class="recent-head">
          <div>
            <h3>最近订单</h3>
            <p>最新 6 笔订单动态</p>
          </div>
          <router-link :to="{ name: 'orders' }">
            查看全部订单
            <el-icon><ArrowRight /></el-icon>
          </router-link>
        </header>

        <div class="table-wrap">
          <el-table :data="recentOrders" empty-text="暂时还没有订单">
            <el-table-column label="订单号" min-width="170">
              <template #default="{ row }">
                <strong class="recent-order-no">{{ row.order_no }}</strong>
              </template>
            </el-table-column>
            <el-table-column label="会员" width="120">
              <template #default="{ row }">
                {{ row.user?.nickname || row.user?.username || '—' }}
              </template>
            </el-table-column>
            <el-table-column label="商品" min-width="190">
              <template #default="{ row }">
                <span class="line-clamp-1">
                  {{ row.items[0]?.product_name || '—' }}
                  <template v-if="row.items.length > 1"> 等 {{ row.items.length }} 种</template>
                </span>
              </template>
            </el-table-column>
            <el-table-column label="金额" width="110">
              <template #default="{ row }">
                <span class="price-text">¥{{ formatPrice(row.total_amount) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="orderStatusType(row.status)" round effect="light">
                  {{ orderStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="下单时间" width="150">
              <template #default="{ row }">
                <span class="recent-time">{{ formatDateTime(row.created_at).slice(0, 16) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80" fixed="right">
              <template #default="{ row }">
                <router-link
                  class="view-link"
                  :to="{ name: 'orders', query: { keyword: row.order_no } }"
                >
                  查看
                </router-link>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { getDashboard } from '../api'
import { useAdminStore } from '../stores/admin'
import {
  formatDateTime,
  formatPrice,
  handleImageError,
  orderStatusText,
  orderStatusType,
  resolveImage,
} from '../utils/format'

const adminStore = useAdminStore()

const loading = ref(true)
const loaded = ref(false)
const error = ref(false)
const stats = ref({})
const chartData = ref({ months: [], sales: [], orders: [] })
const recentOrders = ref([])
const salesChartRef = ref()
const orderChartRef = ref()

let salesChart = null
let orderChart = null

const adminInitial = computed(() =>
  (adminStore.displayName || '管').slice(0, 1).toUpperCase()
)

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '上午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const formatCurrency = (value) => {
  const number = Number(value || 0)
  return `¥${number.toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`
}

const statCards = computed(() => [
  {
    key: 'sales',
    label: '销售额（已支付）',
    value: formatCurrency(stats.value.sales_amount),
    hint: '来自已支付订单的累计金额',
    icon: 'Money',
    tone: 'green',
  },
  {
    key: 'orders',
    label: '订单总数',
    value: Number(stats.value.order_count || 0).toLocaleString('zh-CN'),
    hint: `其中待支付 ${stats.value.pending_payment_count || 0} 笔`,
    icon: 'Tickets',
    tone: 'orange',
  },
  {
    key: 'shipping',
    label: '待发货订单',
    value: Number(stats.value.pending_shipping_count || 0).toLocaleString('zh-CN'),
    hint: '支付成功等待商家发货',
    icon: 'Van',
    tone: 'blue',
  },
  {
    key: 'products',
    label: '商品总数',
    value: Number(stats.value.product_count || 0).toLocaleString('zh-CN'),
    hint: `商品分类 ${stats.value.category_count || 0} 个`,
    icon: 'Goods',
    tone: 'purple',
  },
  {
    key: 'users',
    label: '注册会员',
    value: Number(stats.value.user_count || 0).toLocaleString('zh-CN'),
    hint: '已注册的商城会员总数',
    icon: 'User',
    tone: 'teal',
  },
])

const baseTooltip = {
  trigger: 'axis',
  backgroundColor: 'rgba(255,255,255,0.97)',
  borderColor: '#e8e2d8',
  borderWidth: 1,
  padding: [10, 14],
  textStyle: { color: '#334039', fontSize: 12 },
  extraCssText: 'border-radius: 12px; box-shadow: 0 14px 34px rgba(31,42,36,.12);',
}

const axisLabel = { color: '#9b978c', fontSize: 11 }
const splitLine = { lineStyle: { color: '#efeae1', type: 'dashed' } }

const disposeCharts = () => {
  salesChart?.dispose()
  orderChart?.dispose()
  salesChart = null
  orderChart = null
}

const initCharts = () => {
  disposeCharts()
  if (!chartData.value.months?.length) return

  if (salesChartRef.value) {
    salesChart = echarts.init(salesChartRef.value)
    salesChart.setOption({
      animationDuration: 700,
      color: ['#1f5c4a'],
      tooltip: {
        ...baseTooltip,
        formatter: (params) => {
          const item = Array.isArray(params) ? params[0] : params
          return `<div style="font-size:12px;color:#8d938c;margin-bottom:4px;">${item.axisValue}</div>
            <div style="display:flex;align-items:center;gap:8px;">
              <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#1f5c4a;"></span>
              销售额&nbsp;&nbsp;<strong style="font-size:14px;">¥${Number(item.value).toFixed(2)}</strong>
            </div>`
        },
      },
      grid: { left: 6, right: 14, top: 22, bottom: 4, containLabel: true },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: chartData.value.months,
        axisLine: { lineStyle: { color: '#e6dfd4' } },
        axisTick: { show: false },
        axisLabel: {
          ...axisLabel,
          interval: 0,
          formatter: (value) => String(value).slice(2),
        },
      },
      yAxis: {
        type: 'value',
        minInterval: 1,
        axisLabel,
        splitLine,
      },
      series: [
        {
          name: '销售额',
          type: 'line',
          smooth: true,
          symbol: 'circle',
          symbolSize: 6,
          showSymbol: true,
          lineStyle: { width: 3, color: '#1f5c4a' },
          itemStyle: { color: '#1f5c4a', borderColor: '#fff', borderWidth: 2 },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(31, 92, 74, 0.28)' },
              { offset: 1, color: 'rgba(31, 92, 74, 0.015)' },
            ]),
          },
          data: chartData.value.sales,
        },
      ],
    })
  }

  if (orderChartRef.value) {
    orderChart = echarts.init(orderChartRef.value)
    orderChart.setOption({
      animationDuration: 700,
      color: ['#dd8a58'],
      tooltip: {
        ...baseTooltip,
        formatter: (params) => {
          const item = Array.isArray(params) ? params[0] : params
          return `<div style="font-size:12px;color:#8d938c;margin-bottom:4px;">${item.axisValue}</div>
            <div style="display:flex;align-items:center;gap:8px;">
              <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#dd8a58;"></span>
              订单数量&nbsp;&nbsp;<strong style="font-size:14px;">${Number(item.value)} 笔</strong>
            </div>`
        },
      },
      grid: { left: 6, right: 14, top: 22, bottom: 4, containLabel: true },
      xAxis: {
        type: 'category',
        data: chartData.value.months,
        axisLine: { lineStyle: { color: '#e6dfd4' } },
        axisTick: { alignWithLabel: true, show: false },
        axisLabel: {
          ...axisLabel,
          interval: 0,
          rotate: 35,
          formatter: (value) => String(value).slice(2),
        },
      },
      yAxis: {
        type: 'value',
        minInterval: 1,
        axisLabel,
        splitLine,
      },
      series: [
        {
          name: '订单数量',
          type: 'bar',
          barMaxWidth: 24,
          showBackground: true,
          backgroundStyle: { color: 'rgba(221, 138, 88, 0.07)', borderRadius: [6, 6, 0, 0] },
          itemStyle: {
            borderRadius: [7, 7, 0, 0],
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#df9060' },
              { offset: 1, color: '#f0c8a7' },
            ]),
          },
          data: chartData.value.orders,
        },
      ],
    })
  }
}

const handleResize = () => {
  salesChart?.resize()
  orderChart?.resize()
}

const loadDashboard = async () => {
  loading.value = true
  error.value = false
  loaded.value = false
  try {
    const data = await getDashboard()
    adminStore.setAdmin(data.admin)
    stats.value = data.stats || {}
    chartData.value = data.chart || { months: [], sales: [], orders: [] }
    recentOrders.value = data.recent_orders || []
    loaded.value = true
    await nextTick()
    initCharts()
  } catch (err) {
    error.value = true
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  loadDashboard()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  disposeCharts()
})
</script>

<style scoped>
.dashboard-page {
  gap: 20px;
}

.dashboard-loading {
  min-height: 480px;
}

.error-panel {
  padding: 30px 0;
}

.welcome-band {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  overflow: hidden;
  padding: 28px 32px;
  border-radius: 18px;
  background:
    radial-gradient(circle at 92% 0%, rgba(228, 164, 119, 0.34), transparent 36%),
    linear-gradient(115deg, #153f34 0%, #1f5c4a 62%, #2c7360 100%);
  box-shadow: 0 18px 40px rgba(20, 58, 48, 0.16);
  color: #f7f3ea;
}

.welcome-band::after {
  position: absolute;
  right: 16%;
  bottom: -70px;
  width: 220px;
  height: 220px;
  border: 1px solid rgba(247, 243, 234, 0.1);
  border-radius: 50%;
  content: '';
}

.welcome-copy {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.welcome-copy .eyebrow {
  margin: 0 0 8px;
  color: #e6b38e;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.2em;
}

.welcome-copy h2 {
  margin: 0;
  font-size: clamp(24px, 2.6vw, 32px);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.welcome-desc {
  margin: 8px 0 0;
  color: rgba(247, 243, 234, 0.6);
  font-size: 12px;
}

.welcome-links {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  margin-top: 20px;
}

.welcome-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 7px 13px;
  border: 1px solid rgba(247, 243, 234, 0.16);
  border-radius: 999px;
  color: rgba(247, 243, 234, 0.8);
  font-size: 12px;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.welcome-link:hover {
  border-color: rgba(247, 243, 234, 0.42);
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.welcome-link.primary {
  border-color: transparent;
  background: #f1e7d8;
  color: var(--brand-deep);
  font-weight: 600;
}

.welcome-link.primary strong {
  margin-left: 2px;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 14px;
}

.welcome-link.primary:hover {
  background: #fff;
  color: var(--brand-deep);
}

.welcome-visual {
  position: relative;
  z-index: 1;
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 14px;
  padding: 12px 18px 12px 12px;
  border: 1px solid rgba(247, 243, 234, 0.14);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(8px);
}

.visual-avatar {
  display: inline-flex;
  width: 50px;
  height: 50px;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 1px solid rgba(247, 243, 234, 0.28);
  border-radius: 50%;
  background: rgba(247, 243, 234, 0.2);
  color: #fff;
  font-size: 18px;
  font-weight: 700;
}

.visual-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.visual-meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.visual-meta span {
  color: rgba(247, 243, 234, 0.5);
  font-size: 10px;
}

.visual-meta strong {
  font-size: 14px;
  font-weight: 600;
}

.visual-meta small {
  color: rgba(247, 243, 234, 0.42);
  font-size: 10px;
}

.stats-grid {
  display: grid;
  grid-template-columns: 1.35fr repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: flex-start;
  gap: 13px;
  padding: 18px 16px;
  min-width: 0;
}

.stat-icon {
  display: inline-flex;
  width: 42px;
  height: 42px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  font-size: 20px;
}

.stat-content {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 5px;
}

.stat-label {
  color: #929a93;
  font-size: 11px;
  line-height: 1.4;
}

.stat-value {
  overflow: hidden;
  color: #26332c;
  font-family: 'DIN Alternate', 'Georgia', 'Times New Roman', serif;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stat-content small {
  color: #aaa59a;
  font-size: 10px;
  line-height: 1.5;
}

.stat-card.green .stat-icon {
  background: #e7f0eb;
  color: #1f5c4a;
}

.stat-card.orange .stat-icon {
  background: #fbeee3;
  color: #cc7b48;
}

.stat-card.blue .stat-icon {
  background: #e8eff5;
  color: #4a7392;
}

.stat-card.purple .stat-icon {
  background: #f0ebf7;
  color: #7c679b;
}

.stat-card.teal .stat-icon {
  background: #e6f2f1;
  color: #3c7f7c;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.chart-panel {
  min-width: 0;
  padding: 20px 22px 16px;
}

.chart-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 4px;
}

.chart-head h3 {
  margin: 0;
  color: #2c3932;
  font-size: 15px;
  font-weight: 700;
}

.chart-head p {
  margin: 5px 0 0;
  color: #9c978d;
  font-size: 11px;
  line-height: 1.5;
}

.chart-total {
  flex-shrink: 0;
  color: #607067;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.chart-canvas {
  width: 100%;
  height: 300px;
}

.recent-panel {
  overflow: hidden;
}

.recent-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 20px 22px 14px;
}

.recent-head h3 {
  margin: 0;
  color: #2c3932;
  font-size: 15px;
  font-weight: 700;
}

.recent-head p {
  margin: 5px 0 0;
  color: #9c978d;
  font-size: 11px;
}

.recent-head a {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  gap: 3px;
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
}

.recent-head a:hover {
  color: var(--accent);
}

.recent-order-no {
  color: #35423a;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 12px;
  font-weight: 600;
}

.recent-time {
  color: #90978f;
  font-size: 12px;
}

.view-link {
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
}

.view-link:hover {
  color: var(--accent);
}

@media (max-width: 1400px) {
  .stats-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 1080px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }

  .welcome-visual {
    display: none;
  }
}

@media (max-width: 720px) {
  .welcome-band {
    padding: 22px 20px;
  }

  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .stat-card {
    padding: 14px;
  }

  .chart-panel {
    padding: 18px 14px 12px;
  }

  .chart-head {
    flex-direction: column;
    gap: 8px;
  }

  .chart-canvas {
    height: 260px;
  }

  .recent-head {
    padding: 16px 16px 10px;
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
