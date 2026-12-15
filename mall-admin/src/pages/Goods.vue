<template>
  <div class="admin-page">
    <div class="page-top">
      <div>
        <h2>商品管理</h2>
        <p>维护商品信息、价格、库存与相册。下架的商品会立即从前台商城隐藏。</p>
      </div>
      <el-button type="primary" size="large" @click="openAdd">
        <el-icon class="el-icon--left"><Plus /></el-icon>新增商品
      </el-button>
    </div>

    <div class="panel table-panel">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input
            v-model.trim="filters.keyword"
            class="keyword-input"
            placeholder="搜索商品名称 / 副标题 / 规格"
            clearable
            @keyup.enter="applySearch"
            @clear="applySearch"
          >
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-select
            v-model="filters.category_id"
            placeholder="全部分类"
            clearable
            @change="applySearch"
          >
            <el-option label="全部分类" value="" />
            <el-option
              v-for="item in flatCategories"
              :key="item.id"
              :label="`${item.pid ? '　' : ''}${item.name}`"
              :value="item.id"
            />
          </el-select>
          <el-select v-model="filters.on_sale" placeholder="全部状态" @change="applySearch">
            <el-option label="全部状态" value="" />
            <el-option label="已上架" value="1" />
            <el-option label="已下架" value="0" />
          </el-select>
          <el-button @click="applySearch">
            <el-icon class="el-icon--left"><Search /></el-icon>查询
          </el-button>
          <el-button @click="resetFilters">重置</el-button>
        </div>
        <div class="toolbar-right">
          <el-button :loading="loading" @click="loadGoodsList">
            <el-icon class="el-icon--left"><Refresh /></el-icon>刷新
          </el-button>
        </div>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="goodsList" empty-text="暂无商品，试试调整筛选条件或新增商品">
          <el-table-column label="商品" min-width="300">
            <template #default="{ row }">
              <div class="goods-cell">
                <el-image
                  class="goods-image"
                  :src="resolveImage(row.picture)"
                  :preview-src-list="[resolveImage(row.picture)]"
                  preview-teleported
                  fit="cover"
                >
                  <template #error>
                    <img class="goods-placeholder" src="/images/placeholder.svg" alt="暂无图片" />
                  </template>
                </el-image>
                <div class="goods-info">
                  <strong class="line-clamp-1">{{ row.name }}</strong>
                  <small class="line-clamp-1">{{ row.subtitle || '暂无副标题' }}</small>
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="分类" width="120">
            <template #default="{ row }">
              <span class="category-name">{{ row.category_name }}</span>
            </template>
          </el-table-column>
          <el-table-column label="价格" width="120">
            <template #default="{ row }">
              <div class="price-cell">
                <span class="price-text">¥{{ formatPrice(row.price) }}</span>
                <small v-if="row.original_price">¥{{ formatPrice(row.original_price) }}</small>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="库存" width="100">
            <template #default="{ row }">
              <span class="stock-text" :class="{ low: row.stock <= 10, empty: row.stock === 0 }">
                {{ row.stock }}
              </span>
              <small v-if="row.stock === 0" class="stock-tip">缺货</small>
              <small v-else-if="row.stock <= 10" class="stock-tip low">偏低</small>
            </template>
          </el-table-column>
          <el-table-column prop="sales" label="销量" width="80">
            <template #default="{ row }">
              <span class="sales-text">{{ row.sales }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="130">
            <template #default="{ row }">
              <div class="status-cell">
                <el-switch
                  :model-value="row.on_sale"
                  :loading="row._statusLoading"
                  @change="(value) => toggleStatus(row, value)"
                />
                <span>{{ row.on_sale ? '已上架' : '已下架' }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
              <el-button link type="danger" @click="delRow(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="pager-row">
        <span class="total-text">共 {{ total }} 件商品</span>
        <el-pagination
          v-model:current-page="page"
          background
          layout="prev, pager, next"
          :total="total"
          :page-size="pagesize"
          @current-change="loadGoodsList"
        />
      </div>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="editingId ? '编辑商品' : '新增商品'"
      width="min(780px, 94vw)"
      top="5vh"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <GoodsEdit
        :key="dialogKey"
        :id="editingId"
        @success="onEditSuccess"
        @cancel="dialogVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import GoodsEdit from '../components/GoodsEdit.vue'
import {
  changeGoodsStatus,
  delGoods,
  getCategoryList,
  getGoodsList,
} from '../api'
import { formatPrice, resolveImage } from '../utils/format'

const goodsList = ref([])
const categories = ref([])
const total = ref(0)
const page = ref(1)
const pagesize = 8
const loading = ref(false)
const dialogVisible = ref(false)
const dialogKey = ref(0)
const editingId = ref(0)

const filters = reactive({
  keyword: '',
  category_id: '',
  on_sale: '',
})

const flatCategories = computed(() => {
  const rows = []
  for (const parent of categories.value.filter((item) => item.pid === 0)) {
    rows.push(parent)
    for (const child of categories.value.filter((item) => item.pid === parent.id)) {
      rows.push(child)
    }
  }
  return rows
})

const loadCategories = async () => {
  try {
    categories.value = (await getCategoryList()) || []
  } catch (error) {
    categories.value = []
  }
}

const loadGoodsList = async () => {
  loading.value = true
  try {
    const params = { page: page.value, pagesize }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.category_id) params.category_id = filters.category_id
    if (filters.on_sale !== '') params.on_sale = filters.on_sale
    const data = await getGoodsList(params)
    goodsList.value = (data.list || []).map((item) => ({ ...item, _statusLoading: false }))
    total.value = data.total || 0
  } catch (error) {
    goodsList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const applySearch = () => {
  page.value = 1
  loadGoodsList()
}

const resetFilters = () => {
  filters.keyword = ''
  filters.category_id = ''
  filters.on_sale = ''
  page.value = 1
  loadGoodsList()
}

const openAdd = () => {
  editingId.value = 0
  dialogKey.value += 1
  dialogVisible.value = true
}

const openEdit = (row) => {
  editingId.value = row.id
  dialogKey.value += 1
  dialogVisible.value = true
}

const onEditSuccess = () => {
  dialogVisible.value = false
  loadGoodsList()
}

const toggleStatus = async (row, value) => {
  if (row._statusLoading) return
  row._statusLoading = true
  try {
    await changeGoodsStatus({ id: row.id, on_sale: value })
    row.on_sale = value
  } catch (error) {
    // Keep the old status when the request fails.
  } finally {
    row._statusLoading = false
  }
}

const delRow = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除商品「${row.name}」吗？删除后无法恢复，历史订单仍会保留商品快照。`,
      '删除商品',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    await delGoods({ id: row.id })
    if (goodsList.value.length === 1 && page.value > 1) {
      page.value -= 1
    }
    await loadGoodsList()
  } catch (error) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  }
}

onMounted(() => {
  loadCategories()
  loadGoodsList()
})
</script>

<style scoped>
.goods-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.goods-image {
  width: 58px;
  height: 58px;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 10px;
  background: #f3eee5;
}

.goods-placeholder {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.goods-info {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 5px;
}

.goods-info strong {
  color: #344039;
  font-size: 13px;
  font-weight: 600;
}

.goods-info small {
  color: #a09b91;
  font-size: 11px;
}

.category-name {
  color: #68746c;
  font-size: 12px;
}

.price-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.price-cell .price-text {
  font-size: 15px;
}

.price-cell small {
  color: #b0aa9f;
  font-size: 10px;
  text-decoration: line-through;
}

.stock-text {
  color: #445149;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 14px;
}

.stock-text.low {
  color: #c17b4e;
}

.stock-text.empty {
  color: #b1564b;
}

.stock-tip {
  margin-left: 5px;
  color: #a7a196;
  font-size: 10px;
}

.stock-tip.low {
  color: #c17b4e;
}

.sales-text {
  color: #67736b;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 13px;
}

.status-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-cell span {
  color: #737d76;
  font-size: 12px;
}
</style>
