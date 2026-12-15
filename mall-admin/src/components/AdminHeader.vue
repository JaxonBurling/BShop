<template>
  <header class="admin-header">
    <div class="header-left">
      <button class="menu-toggle" type="button" aria-label="打开菜单" @click="$emit('toggle-menu')">
        <el-icon><Menu /></el-icon>
      </button>
      <div>
        <p class="header-crumb">晴川优品 / 运营后台</p>
        <h1>{{ pageTitle }}</h1>
      </div>
    </div>

    <div class="header-right">
      <a class="store-link" :href="config.storeURL" target="_blank" rel="noopener">
        <el-icon><Shop /></el-icon>
        <span>前台商城</span>
        <el-icon class="link-arrow"><TopRight /></el-icon>
      </a>

      <span class="header-divider"></span>

      <el-dropdown trigger="click" @command="onCommand">
        <button class="admin-trigger" type="button" aria-label="管理员菜单">
          <span class="admin-avatar">
            <img
              v-if="adminStore.avatar"
              :src="resolveImage(adminStore.avatar)"
              :alt="adminStore.displayName"
              @error="handleImageError"
            />
            <span v-else>{{ initial }}</span>
          </span>
          <span class="admin-name">{{ adminStore.displayName }}</span>
          <el-icon><ArrowDown /></el-icon>
        </button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="settings">
              <el-icon><Setting /></el-icon>个人中心
            </el-dropdown-item>
            <el-dropdown-item divided command="logout">
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import config from '../config'
import { useAdminStore } from '../stores/admin'
import { handleImageError, resolveImage } from '../utils/format'

defineEmits(['toggle-menu'])

const route = useRoute()
const router = useRouter()
const adminStore = useAdminStore()

const pageTitle = computed(() => route.meta.title || '运营后台')
const initial = computed(() => (adminStore.displayName || '管').slice(0, 1).toUpperCase())

const onCommand = async (command) => {
  if (command === 'settings') {
    router.push({ name: 'settings' })
    return
  }
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出管理后台吗？', '退出登录', {
        confirmButtonText: '退出',
        cancelButtonText: '取消',
        type: 'warning',
      })
      adminStore.logout()
      router.replace({ name: 'login' })
      ElMessage.success('已安全退出')
    } catch (error) {
      // Cancelled by the user.
    }
  }
}
</script>

<style scoped>
.admin-header {
  position: sticky;
  top: 0;
  z-index: 15;
  display: flex;
  min-height: 66px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 28px;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
}

.header-left {
  display: flex;
  min-width: 0;
  align-items: center;
  gap: 14px;
}

.menu-toggle {
  display: none;
  width: 36px;
  height: 36px;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: #fff;
  color: #4e5b53;
  cursor: pointer;
  font-size: 18px;
}

.header-crumb {
  margin: 0 0 3px;
  color: #a29d93;
  font-size: 10px;
  letter-spacing: 0.08em;
}

.header-left h1 {
  margin: 0;
  color: var(--ink);
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.header-right {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 16px;
}

.store-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #647169;
  font-size: 12px;
  transition: color 0.2s ease;
}

.store-link:hover {
  color: var(--brand);
}

.link-arrow {
  font-size: 11px;
  opacity: 0.6;
}

.header-divider {
  width: 1px;
  height: 22px;
  background: #e8e2d8;
}

.admin-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 4px 6px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: #3e4a43;
  cursor: pointer;
  font-size: 13px;
}

.admin-trigger:hover {
  background: #f6f3ec;
}

.admin-avatar {
  display: inline-flex;
  width: 32px;
  height: 32px;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 13px;
  font-weight: 700;
}

.admin-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.admin-name {
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 960px) {
  .admin-header {
    padding: 0 16px;
  }

  .menu-toggle {
    display: inline-flex;
  }
}

@media (max-width: 640px) {
  .store-link span,
  .admin-name {
    display: none;
  }

  .header-crumb {
    display: none;
  }

  .header-left h1 {
    font-size: 16px;
  }

  .header-right {
    gap: 10px;
  }
}
</style>
