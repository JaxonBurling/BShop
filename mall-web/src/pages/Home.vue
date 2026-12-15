<template>
  <div class="home">
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">QINGCHUAN SELECT · 2026 生活选物</p>
          <h1>
            把日常，
            <em>过成喜欢的样子。</em>
          </h1>
          <p class="lead">
            从清晨的一只马克杯，到夜晚陪伴你的那束暖光。我们认真挑选每一件小物，
            让实用与好看在生活里自然相遇。
          </p>
          <div class="hero-actions">
            <el-button type="primary" size="large" round @click="router.push({ name: 'products' })">
              探索全部好物
              <el-icon class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
            <button type="button" class="text-action" @click="scrollToFeatured">
              看看本周精选
              <el-icon><Bottom /></el-icon>
            </button>
          </div>
          <div class="hero-trust">
            <span><el-icon><CircleCheck /></el-icon>正品保障</span>
            <span><el-icon><Van /></el-icon>全场包邮</span>
            <span><el-icon><RefreshLeft /></el-icon>7天无理由</span>
          </div>
        </div>

        <div class="hero-visual">
          <div class="hero-arch" aria-hidden="true"></div>
          <div class="hero-image-wrap">
            <img src="/images/hero.jpg" alt="晴川优品精选生活空间" />
          </div>
          <router-link
            v-if="featured"
            class="floating-product"
            :to="{ name: 'product', params: { id: featured.id } }"
          >
            <span class="float-tag">本周人气</span>
            <span class="float-content">
              <img
                :src="resolveImage(featured.picture)"
                :alt="featured.name"
              />
              <span class="float-text">
                <strong class="line-clamp-1">{{ featured.name }}</strong>
                <span class="price">
                  <span class="symbol">¥</span>{{ formatPrice(featured.price) }}
                </span>
              </span>
              <el-icon class="float-arrow"><ArrowRight /></el-icon>
            </span>
          </router-link>
          <span class="round-note">NEW<br />SEASON</span>
        </div>
      </div>
    </section>

    <section ref="categoriesSection" class="category-section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow">SHOP BY CATEGORY</p>
            <h2>顺着生活场景，慢慢逛</h2>
          </div>
          <router-link class="more" :to="{ name: 'products' }">
            查看全部商品
            <el-icon><ArrowRight /></el-icon>
          </router-link>
        </div>

        <div class="category-grid">
          <router-link
            v-for="category in categories"
            :key="category.id"
            class="category-tile"
            :to="{ name: 'products', query: { category_id: category.id } }"
          >
            <span class="category-image">
              <img
                :src="resolveImage(category.picture)"
                :alt="category.name"
                loading="lazy"
                @error="handleImageError"
              />
            </span>
            <strong>{{ category.name }}</strong>
            <small class="line-clamp-1">
              {{ (category.children || []).map((item) => item.name).join(' · ') }}
            </small>
          </router-link>
        </div>
      </div>
    </section>

    <section id="featured" class="product-section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow">WEEKLY PICKS</p>
            <h2>本周精选</h2>
          </div>
          <router-link class="more" :to="{ name: 'products', query: { sort: 'sales' } }">
            按销量逛
            <el-icon><ArrowRight /></el-icon>
          </router-link>
        </div>

        <div v-loading="loading" class="product-grid">
          <template v-if="!failed">
            <ProductCard
              v-for="product in hotProducts"
              :key="product.id"
              :product="product"
            />
          </template>
          <div v-else class="load-failed">
            <EmptyPanel
              icon="Warning"
              title="暂时没有加载到商品"
              description="请确认后端服务已启动，然后再试一次。"
            >
              <el-button type="primary" round @click="loadHome">重新加载</el-button>
            </EmptyPanel>
          </div>
        </div>
      </div>
    </section>

    <section class="promise-band">
      <div class="container promise-grid">
        <div class="promise-item">
          <span class="promise-icon"><el-icon><CircleCheck /></el-icon></span>
          <div>
            <strong>认真选品</strong>
            <small>每一件都经过反复比较与筛选</small>
          </div>
        </div>
        <div class="promise-item">
          <span class="promise-icon"><el-icon><Van /></el-icon></span>
          <div>
            <strong>全场包邮</strong>
            <small>下单即享快递配送，无需凑单</small>
          </div>
        </div>
        <div class="promise-item">
          <span class="promise-icon"><el-icon><RefreshLeft /></el-icon></span>
          <div>
            <strong>7天无理由</strong>
            <small>收到商品后 7 天内可申请退换</small>
          </div>
        </div>
        <div class="promise-item">
          <span class="promise-icon"><el-icon><Service /></el-icon></span>
          <div>
            <strong>贴心客服</strong>
            <small>售前售后问题都可以随时咨询</small>
          </div>
        </div>
      </div>
    </section>

    <section class="product-section new-section">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow">JUST ARRIVED</p>
            <h2>新近上架</h2>
          </div>
          <router-link class="more" :to="{ name: 'products', query: { sort: 'newest' } }">
            查看新品
            <el-icon><ArrowRight /></el-icon>
          </router-link>
        </div>

        <div v-loading="loading" class="product-grid">
          <ProductCard
            v-for="product in newProducts"
            :key="product.id"
            :product="product"
          />
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import ProductCard from '../components/ProductCard.vue'
import EmptyPanel from '../components/EmptyPanel.vue'
import { getHome } from '../api'
import {
  formatPrice,
  handleImageError,
  resolveImage,
} from '../utils/format'

const router = useRouter()
const loading = ref(true)
const failed = ref(false)
const categories = ref([])
const hotProducts = ref([])
const newProducts = ref([])
const featured = ref(null)
const categoriesSection = ref(null)

const loadHome = async () => {
  loading.value = true
  failed.value = false
  try {
    const data = await getHome()
    categories.value = data.categories || []
    hotProducts.value = data.hot_products || []
    newProducts.value = data.new_products || []
    featured.value =
      hotProducts.value.find((item) => item.id === 1) || hotProducts.value[0] || null
  } catch (error) {
    failed.value = true
  } finally {
    loading.value = false
  }
}

const scrollToFeatured = () => {
  document.querySelector('#featured')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

onMounted(loadHome)
</script>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  padding: 58px 0 64px;
  background:
    radial-gradient(circle at 88% 18%, rgba(221, 138, 88, 0.16), transparent 28%),
    radial-gradient(circle at 8% 88%, rgba(31, 92, 74, 0.1), transparent 30%),
    #f1ede4;
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  align-items: center;
  gap: 48px;
}

.hero-copy .eyebrow {
  margin-bottom: 20px;
}

.hero-copy h1 {
  margin: 0;
  color: var(--ink);
  font-size: clamp(40px, 5vw, 64px);
  font-weight: 800;
  letter-spacing: -0.035em;
  line-height: 1.17;
}

.hero-copy h1 em {
  display: inline-block;
  color: var(--brand);
  font-style: normal;
}

.lead {
  max-width: 500px;
  margin: 24px 0 30px;
  color: #6c746d;
  font-size: 15px;
  line-height: 1.95;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 22px;
}

.hero-actions :deep(.el-button--large) {
  height: 50px;
  padding: 0 28px;
  font-size: 14px;
  letter-spacing: 0.04em;
}

.text-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 0;
  border: 0;
  border-bottom: 1px solid #b9b2a4;
  background: transparent;
  color: #47534c;
  cursor: pointer;
  font-size: 13px;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.text-action:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.hero-trust {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 22px;
  margin-top: 34px;
  color: #7d837c;
  font-size: 12px;
}

.hero-trust span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.hero-trust .el-icon {
  color: var(--brand);
  font-size: 15px;
}

.hero-visual {
  position: relative;
  padding: 18px 16px 36px 28px;
}

.hero-arch {
  position: absolute;
  top: 0;
  right: 0;
  width: 78%;
  height: 92%;
  border-radius: 220px 220px 40px 40px;
  background: #dbe4da;
}

.hero-image-wrap {
  position: relative;
  overflow: hidden;
  aspect-ratio: 1 / 0.93;
  border-radius: 230px 230px 28px 28px;
  box-shadow: 0 28px 55px rgba(34, 50, 40, 0.18);
}

.hero-image-wrap img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
}

.floating-product {
  position: absolute;
  bottom: 2px;
  left: -12px;
  display: block;
  width: min(290px, 78%);
  padding: 10px;
  border: 1px solid rgba(255, 255, 255, 0.8);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 20px 36px rgba(31, 42, 36, 0.16);
  backdrop-filter: blur(10px);
  transition: transform 0.2s ease;
}

.floating-product:hover {
  transform: translateY(-3px);
}

.float-tag {
  display: inline-block;
  margin: 0 0 8px 4px;
  color: var(--accent);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.float-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.float-content img {
  width: 62px;
  height: 62px;
  flex-shrink: 0;
  border-radius: 12px;
  object-fit: cover;
}

.float-text {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 6px;
}

.float-text strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
}

.float-text .price {
  font-size: 17px;
}

.float-arrow {
  flex-shrink: 0;
  color: #b0a99d;
}

.round-note {
  position: absolute;
  top: 36px;
  right: -6px;
  display: inline-flex;
  width: 74px;
  height: 74px;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(31, 92, 74, 0.22);
  border-radius: 50%;
  background: rgba(247, 243, 234, 0.92);
  color: var(--brand);
  font-family: 'Georgia', 'Times New Roman', serif;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.16em;
  line-height: 1.5;
  text-align: center;
  transform: rotate(10deg);
}

.category-section {
  padding: 60px 0 20px;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 20px;
}

.category-tile {
  display: flex;
  align-items: center;
  flex-direction: column;
  padding: 20px 14px 22px;
  border: 1px solid transparent;
  border-radius: 20px;
  background: #fff;
  text-align: center;
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.category-tile:hover {
  transform: translateY(-4px);
  border-color: var(--line);
  box-shadow: 0 18px 36px rgba(31, 42, 36, 0.07);
}

.category-image {
  display: block;
  width: min(132px, 100%);
  overflow: hidden;
  aspect-ratio: 1;
  margin-bottom: 16px;
  border-radius: 50%;
  background: #ece7dd;
}

.category-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.category-tile:hover .category-image img {
  transform: scale(1.06);
}

.category-tile strong {
  color: var(--ink);
  font-size: 15px;
  font-weight: 600;
}

.category-tile small {
  max-width: 100%;
  margin-top: 7px;
  color: #9a978d;
  font-size: 11px;
}

.product-section {
  padding: 58px 0 10px;
}

.product-grid {
  display: grid;
  min-height: 240px;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 22px;
}

.load-failed {
  grid-column: 1 / -1;
  border-radius: 20px;
  background: #fff;
}

.promise-band {
  margin: 62px 0 4px;
  background: #173f35;
  color: #f3efe5;
}

.promise-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 30px;
  padding: 34px 0;
}

.promise-item {
  display: flex;
  align-items: center;
  gap: 14px;
}

.promise-icon {
  display: inline-flex;
  width: 46px;
  height: 46px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(243, 239, 229, 0.18);
  border-radius: 50%;
  color: #e4b08c;
  font-size: 21px;
}

.promise-item div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.promise-item strong {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.promise-item small {
  color: rgba(243, 239, 229, 0.55);
  font-size: 11px;
  line-height: 1.5;
}

.new-section {
  padding-top: 58px;
}

@media (max-width: 1080px) {
  .hero-grid {
    gap: 28px;
  }

  .category-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .product-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .promise-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 860px) {
  .hero {
    padding: 38px 0 46px;
  }

  .hero-grid {
    grid-template-columns: 1fr;
  }

  .hero-copy h1 {
    font-size: clamp(38px, 8vw, 54px);
  }

  .hero-visual {
    max-width: 560px;
    margin: 0 auto;
  }

  .hero-image-wrap {
    aspect-ratio: 1 / 0.78;
  }

  .product-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
  }
}

@media (max-width: 600px) {
  .hero-visual {
    padding: 12px 8px 60px 0;
  }

  .hero-image-wrap {
    border-radius: 180px 180px 22px 22px;
  }

  .hero-arch {
    border-radius: 180px 180px 30px 30px;
  }

  .floating-product {
    bottom: 0;
    left: 0;
    width: min(270px, 86%);
  }

  .round-note {
    top: 24px;
    right: 0;
    width: 62px;
    height: 62px;
    font-size: 9px;
  }

  .hero-actions {
    gap: 16px;
  }

  .category-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .category-tile {
    padding: 16px 10px 18px;
  }

  .promise-grid {
    grid-template-columns: 1fr;
    gap: 20px;
    padding: 28px 0;
  }

  .promise-band {
    margin-top: 46px;
  }

  .product-section {
    padding-top: 46px;
  }
}
</style>
