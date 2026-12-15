<template>
  <div class="side-menu">
    <div class="side-brand">
      <BrandLogo light />
      <span class="brand-tag">运营管理后台</span>
    </div>

    <el-menu
      router
      :default-active="route.path"
      class="side-nav"
      background-color="transparent"
      text-color="rgba(248, 244, 234, 0.68)"
      active-text-color="#ffffff"
      @select="onSelect"
    >
      <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path">
        <el-icon><component :is="item.icon" /></el-icon>
        <span>{{ item.label }}</span>
      </el-menu-item>
    </el-menu>

    <div class="side-foot">
      <div class="side-note">
        <span class="note-dot"></span>
        <div>
          <strong>课程设计演示项目</strong>
          <small>晴川优品 · v1.0.0</small>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import BrandLogo from './BrandLogo.vue'

const emit = defineEmits(['select'])
const route = useRoute()

const menuItems = [
  { path: '/dashboard', label: '数据概览', icon: 'DataLine' },
  { path: '/category', label: '分类管理', icon: 'FolderOpened' },
  { path: '/goods', label: '商品管理', icon: 'Goods' },
  { path: '/orders', label: '订单管理', icon: 'Tickets' },
  { path: '/users', label: '会员管理', icon: 'User' },
  { path: '/settings', label: '个人中心', icon: 'Setting' },
]

const onSelect = () => {
  emit('select')
}
</script>

<style scoped>
.side-menu {
  display: flex;
  height: 100%;
  flex-direction: column;
  background: #143a30;
  color: #f6f2e9;
}

.side-brand {
  padding: 26px 22px 18px;
}

.brand-tag {
  display: inline-block;
  margin: 12px 0 0 3px;
  padding: 4px 10px;
  border: 1px solid rgba(247, 243, 234, 0.16);
  border-radius: 999px;
  color: rgba(248, 244, 234, 0.62);
  font-size: 10px;
  letter-spacing: 0.12em;
}

.side-nav {
  flex: 1;
  padding: 12px 12px 0;
  border-right: 0;
  overflow-y: auto;
}

.side-nav :deep(.el-menu-item) {
  position: relative;
  height: 46px;
  margin-bottom: 5px;
  border-radius: 11px;
  font-size: 13px;
  letter-spacing: 0.02em;
  transition: background 0.2s ease, color 0.2s ease;
}

.side-nav :deep(.el-menu-item .el-icon) {
  margin-right: 10px;
  font-size: 17px;
}

.side-nav :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.06) !important;
  color: #fff !important;
}

.side-nav :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(221, 138, 88, 0.24), rgba(255, 255, 255, 0.07)) !important;
  color: #fff !important;
  font-weight: 600;
}

.side-nav :deep(.el-menu-item.is-active)::before {
  position: absolute;
  top: 12px;
  bottom: 12px;
  left: 0;
  width: 3px;
  border-radius: 999px;
  background: #e4a273;
  content: '';
}

.side-foot {
  padding: 18px 16px 20px;
}

.side-note {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px 12px;
  border: 1px solid rgba(248, 244, 234, 0.1);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
}

.note-dot {
  width: 7px;
  height: 7px;
  flex-shrink: 0;
  border-radius: 50%;
  background: #7fb096;
  box-shadow: 0 0 0 3px rgba(127, 176, 150, 0.14);
}

.side-note div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.side-note strong {
  color: rgba(248, 244, 234, 0.8);
  font-size: 11px;
  font-weight: 500;
}

.side-note small {
  color: rgba(248, 244, 234, 0.38);
  font-size: 10px;
}
</style>
