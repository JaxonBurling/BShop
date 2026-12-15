<template>
  <div class="shop-layout">
    <SiteHeader />
    <main class="shop-main">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <SiteFooter />
  </div>
</template>

<script setup>
import SiteHeader from '../components/SiteHeader.vue'
import SiteFooter from '../components/SiteFooter.vue'
</script>

<style scoped>
.shop-layout {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
}

.shop-main {
  flex: 1;
}
</style>
