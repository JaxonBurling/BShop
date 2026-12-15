<template>
  <div class="admin-layout">
    <aside class="admin-aside">
      <SideMenu />
    </aside>

    <div class="admin-main">
      <AdminHeader @toggle-menu="mobileMenuOpen = true" />
      <main class="admin-content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>

    <el-drawer
      v-model="mobileMenuOpen"
      direction="ltr"
      size="248px"
      :with-header="false"
      class="menu-drawer"
    >
      <SideMenu @select="mobileMenuOpen = false" />
    </el-drawer>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AdminHeader from '../components/AdminHeader.vue'
import SideMenu from '../components/SideMenu.vue'
import { getAdmin } from '../api'
import { useAdminStore } from '../stores/admin'

const adminStore = useAdminStore()
const mobileMenuOpen = ref(false)

const loadAdmin = async () => {
  try {
    const data = await getAdmin()
    adminStore.setAdmin(data)
  } catch (error) {
    // The request interceptor handles expired sessions.
  }
}

onMounted(loadAdmin)
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: var(--page-bg);
}

.admin-aside {
  position: sticky;
  top: 0;
  width: 236px;
  height: 100vh;
  flex-shrink: 0;
  background: #143a30;
}

.admin-main {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
}

.admin-content {
  flex: 1;
  padding: 26px 28px 40px;
}

@media (max-width: 960px) {
  .admin-aside {
    display: none;
  }

  .admin-content {
    padding: 20px 16px 32px;
  }
}
</style>

<style>
.menu-drawer .el-drawer__body {
  padding: 0;
  background: #143a30;
}
</style>
