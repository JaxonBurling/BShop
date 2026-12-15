<template>
  <div class="page-shell not-found">
    <div class="container">
      <div class="not-found-card surface">
        <p class="code">404</p>
        <p class="eyebrow">PAGE NOT FOUND</p>
        <h1 class="page-title">这条路好像走不通</h1>
        <p class="page-desc">你访问的页面不存在，或者已经被移走了。不如回到首页，继续慢慢逛。</p>
        <div class="actions">
          <el-button type="primary" size="large" round @click="router.push({ name: 'home' })">
            回到首页
          </el-button>
          <el-button size="large" round @click="router.push({ name: 'products' })">
            逛逛全部商品
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<style scoped>
.not-found {
  display: flex;
  align-items: center;
  min-height: 64vh;
}

.not-found-card {
  padding: 70px 30px;
  text-align: center;
}

.code {
  margin: 0 0 8px;
  color: var(--brand);
  font-family: 'Georgia', 'Times New Roman', serif;
  font-size: clamp(72px, 12vw, 120px);
  font-weight: 700;
  letter-spacing: -0.04em;
  line-height: 1;
}

.not-found-card .page-title {
  margin-top: 12px;
}

.not-found-card .page-desc {
  max-width: 480px;
  margin-right: auto;
  margin-left: auto;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  margin-top: 28px;
}
</style>
