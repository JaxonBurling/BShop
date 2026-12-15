<template>
  <div class="page-shell">
    <div class="container">
      <nav class="crumbs" aria-label="面包屑">
        <router-link to="/">首页</router-link>
        <el-icon><ArrowRight /></el-icon>
        <span>{{ activeCategory ? activeCategory.name : '全部商品' }}</span>
      </nav>

      <div class="list-layout">
        <aside class="sidebar surface">
          <div class="sidebar-head">
            <span class="eyebrow">CATEGORIES</span>
            <h3>商品分类</h3>
          </div>
          <div class="category-nav">
            <button
              type="button"
              class="category-link all"
              :class="{ active: activeCategoryId === '' }"
              @click="setCategory('')"
            >
              全部商品
            </button>
            <div v-for="category in categories" :key="category.id" class="category-group">
              <button
                type="button"
                class="category-link parent"
                :class="{ active: activeCategoryId === String(category.id) }"
                @click="setCategory(String(category.id))"
              >
                {{ category.name }}
              </button>
              <button
                v-for="child in category.children"
                :key="child.id"
                type="button"
                class="category-link child"
                :class="{ active: activeCategoryId === String(child.id) }"
                @click="setCategory(String(child.id))"
              >
                {{ child.name }}
              </button>
            </div>
          </div>
          <div class="sidebar-note">
            <el-icon><MagicStick /></el-icon>
            <p>不知道选什么？<br />看看大家最近都在买什么。</p>
            <router-link :to="{ name: 'products', query: { sort: 'sales' } }">
              按销量逛逛
              <el-icon><ArrowRight /></el-icon>
            </router-link>
          </div>
        </aside>

        <section class="content">
          <header class="list-head">
            <div>
              <p class="eyebrow">{{ keyword ? 'SEARCH RESULT' : 'ALL GOODS' }}</p>
              <h1 class="page-title">
                <template v-if="keyword">搜索“{{ keyword }}”</template>
                <template v-else>{{ activeCategory ? activeCategory.name : '全部商品' }}</template>
              </h1>
              <p class="page-desc">
                <template v-if="keyword">
                  找到 {{ total }} 件相关好物
                </template>
                <template v-else>
                  共 {{ total }} 件好物，慢慢挑选喜欢的那一件
                </template>
              </p>
            </div>
            <div class="list-tools">
              <el-select
                class="mobile-category"
                :model-value="activeCategoryId"
                placeholder="选择分类"
                @change="setCategory"
              >
                <el-option label="全部商品" value="" />
                <template v-for="category in categories" :key="category.id">
                  <el-option :label="category.name" :value="String(category.id)" />
                  <el-option
                    v-for="child in category.children"
                    :key="child.id"
                    :label="`　${child.name}`"
                    :value="String(child.id)"
                  />
                </template>
              </el-select>
              <button
                v-if="hasFilter"
                type="button"
                class="clear-filter"
                @click="resetFilters"
              >
                <el-icon><RefreshLeft /></el-icon>
                清除筛选
              </button>
            </div>
          </header>

          <div class="sort-bar">
            <button
              v-for="option in sortOptions"
              :key="option.value"
              type="button"
              class="sort-item"
              :class="{ active: activeSort === option.value }"
              @click="setSort(option.value)"
            >
              {{ option.label }}
            </button>
            <span class="result-count">共 {{ total }} 件</span>
          </div>

          <div v-loading="loading" class="product-area">
            <div v-if="!loading && products.length === 0" class="empty-card surface">
              <EmptyPanel
                icon="Search"
                title="没有找到相关商品"
                :description="
                  keyword
                    ? '换一个关键词试试，或者看看全部商品。'
                    : '这个分类下暂时还没有上架商品。'
                "
              >
                <el-button type="primary" round @click="resetFilters">看看全部商品</el-button>
              </EmptyPanel>
            </div>
            <div v-else class="product-grid">
              <ProductCard
                v-for="product in products"
                :key="product.id"
                :product="product"
              />
            </div>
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
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProductCard from '../components/ProductCard.vue'
import EmptyPanel from '../components/EmptyPanel.vue'
import { getCategories, getProducts } from '../api'

const route = useRoute()
const router = useRouter()

const categories = ref([])
const products = ref([])
const total = ref(0)
const loading = ref(true)
const pagesize = 9

const sortOptions = [
  { value: 'default', label: '综合推荐' },
  { value: 'sales', label: '销量优先' },
  { value: 'price_asc', label: '价格从低到高' },
  { value: 'price_desc', label: '价格从高到低' },
  { value: 'newest', label: '最新上架' },
]

const page = computed(() => {
  const value = Number.parseInt(route.query.page, 10)
  return Number.isFinite(value) && value > 0 ? value : 1
})

const keyword = computed(() =>
  typeof route.query.keyword === 'string' ? route.query.keyword.trim() : ''
)

const activeCategoryId = computed(() => {
  const value = route.query.category_id
  return value === undefined || value === null ? '' : String(value)
})

const activeSort = computed(() => {
  const value = route.query.sort
  return sortOptions.some((item) => item.value === value) ? value : 'default'
})

const flatCategories = computed(() => {
  const rows = []
  for (const category of categories.value) {
    rows.push({ ...category, level: 1 })
    for (const child of category.children || []) {
      rows.push({ ...child, level: 2 })
    }
  }
  return rows
})

const activeCategory = computed(() =>
  flatCategories.value.find((item) => String(item.id) === activeCategoryId.value)
)

const hasFilter = computed(
  () => Boolean(keyword.value) || activeCategoryId.value !== '' || activeSort.value !== 'default'
)

const setCategory = (categoryId) => {
  router.push({
    name: 'products',
    query: {
      ...(keyword.value ? { keyword: keyword.value } : {}),
      ...(categoryId ? { category_id: categoryId } : {}),
      ...(activeSort.value !== 'default' ? { sort: activeSort.value } : {}),
    },
  })
}

const setSort = (sort) => {
  router.push({
    name: 'products',
    query: {
      ...(keyword.value ? { keyword: keyword.value } : {}),
      ...(activeCategoryId.value ? { category_id: activeCategoryId.value } : {}),
      ...(sort !== 'default' ? { sort } : {}),
    },
  })
}

const onPageChange = (nextPage) => {
  router.push({
    name: 'products',
    query: {
      ...route.query,
      page: nextPage > 1 ? String(nextPage) : undefined,
    },
  })
}

const resetFilters = () => {
  router.push({ name: 'products' })
}

const loadCategories = async () => {
  try {
    categories.value = await getCategories()
  } catch (error) {
    categories.value = []
  }
}

const loadProducts = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      pagesize,
      sort: activeSort.value,
    }
    if (keyword.value) params.keyword = keyword.value
    if (activeCategoryId.value) params.category_id = activeCategoryId.value
    const data = await getProducts(params)
    products.value = data.list || []
    total.value = data.total || 0
  } catch (error) {
    products.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

watch(
  () => route.fullPath,
  () => {
    loadProducts()
  }
)

onMounted(() => {
  loadCategories()
  loadProducts()
})
</script>

<style scoped>
.crumbs {
  display: flex;
  align-items: center;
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

.list-layout {
  display: grid;
  grid-template-columns: 232px minmax(0, 1fr);
  gap: 30px;
  align-items: start;
}

.sidebar {
  position: sticky;
  top: 22px;
  padding: 22px 18px 18px;
}

.sidebar-head {
  padding: 0 8px 16px;
  border-bottom: 1px solid #eee9df;
}

.sidebar-head .eyebrow {
  margin-bottom: 6px;
  font-size: 10px;
}

.sidebar-head h3 {
  margin: 0;
  font-size: 19px;
  letter-spacing: -0.01em;
}

.category-nav {
  padding: 14px 0 6px;
}

.category-group {
  padding: 6px 0 10px;
}

.category-link {
  display: block;
  width: 100%;
  padding: 7px 10px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: #5e6962;
  cursor: pointer;
  font-size: 13px;
  text-align: left;
  transition: background 0.2s ease, color 0.2s ease;
}

.category-link:hover {
  background: #f6f3ec;
  color: var(--brand);
}

.category-link.active {
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: 600;
}

.category-link.parent {
  color: #2f3b35;
  font-weight: 600;
}

.category-link.child {
  padding-left: 25px;
  font-size: 12px;
}

.category-link.all {
  margin-bottom: 4px;
  color: #2f3b35;
  font-weight: 600;
}

.sidebar-note {
  margin-top: 12px;
  padding: 16px;
  border-radius: 14px;
  background: #f6f1e7;
  color: #7d8179;
  font-size: 12px;
  line-height: 1.8;
}

.sidebar-note .el-icon:first-child {
  color: var(--accent);
  font-size: 19px;
}

.sidebar-note p {
  margin: 8px 0 10px;
}

.sidebar-note a {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--brand);
  font-weight: 600;
}

.list-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 22px;
}

.page-title {
  font-size: clamp(26px, 3vw, 36px);
}

.list-tools {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 10px;
}

.mobile-category {
  display: none;
}

.clear-filter {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 8px 12px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: #fff;
  color: #6d756e;
  cursor: pointer;
  font-size: 12px;
}

.clear-filter:hover {
  border-color: #bfd1c8;
  color: var(--brand);
}

.sort-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
  padding: 7px 8px;
  border-radius: 14px;
  background: #fff;
  box-shadow: 0 8px 24px rgba(31, 42, 36, 0.04);
  overflow-x: auto;
}

.sort-item {
  flex-shrink: 0;
  padding: 8px 14px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: #6a746d;
  cursor: pointer;
  font-size: 12px;
  transition: background 0.2s ease, color 0.2s ease;
}

.sort-item:hover {
  color: var(--brand);
}

.sort-item.active {
  background: var(--brand);
  color: #fff;
  font-weight: 600;
}

.result-count {
  flex-shrink: 0;
  margin-left: auto;
  padding: 0 8px;
  color: #9b978e;
  font-size: 12px;
}

.product-area {
  min-height: 320px;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.empty-card {
  overflow: hidden;
}

.pager {
  display: flex;
  justify-content: center;
  padding: 36px 0 4px;
}

@media (max-width: 1100px) {
  .product-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .list-layout {
    display: block;
  }

  .sidebar {
    display: none;
  }

  .mobile-category {
    display: block;
    width: 160px;
  }

  .list-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
  }

  .list-tools {
    width: 100%;
    justify-content: space-between;
  }
}

@media (max-width: 560px) {
  .product-grid {
    gap: 12px;
  }

  .sort-bar {
    margin-right: -14px;
    margin-left: -14px;
    border-radius: 0;
    padding-right: 14px;
    padding-left: 14px;
  }

  .result-count {
    display: none;
  }

  .mobile-category {
    width: 150px;
  }
}
</style>
