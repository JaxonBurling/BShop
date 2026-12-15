<template>
  <div class="empty-panel">
    <div class="empty-icon">
      <el-icon :size="34"><component :is="icon" /></el-icon>
    </div>
    <h3>{{ title }}</h3>
    <p>{{ description }}</p>
    <slot />
  </div>
</template>

<script setup>
defineProps({
  icon: {
    type: String,
    default: 'Box',
  },
  title: {
    type: String,
    default: '这里空空如也',
  },
  description: {
    type: String,
    default: '换个条件试试看吧。',
  },
})
</script>

<style scoped>
.empty-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.empty-icon {
  display: inline-flex;
  width: 78px;
  height: 78px;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
}

.empty-panel h3 {
  margin: 18px 0 8px;
  font-size: 18px;
  font-weight: 700;
}

.empty-panel p {
  max-width: 380px;
  margin: 0 0 22px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.8;
}
</style>
