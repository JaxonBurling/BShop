<template>
  <router-link to="/" class="brand" :class="{ light }" aria-label="晴川优品首页">
    <span class="mark" aria-hidden="true">
      <svg viewBox="0 0 48 48" role="img">
        <rect width="48" height="48" rx="14" fill="currentColor" />
        <path
          d="M13.5 28.5c4.8-11.7 16.2-14 23-13.8.8 9.8-2.6 19.3-14.2 21.7-4.4.9-8.1-2.5-8.8-7.9Z"
          fill="#f7f3ea"
        />
        <path
          d="M16.8 31.2c4.8-5.8 9.7-9.3 15.2-11.6"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
        />
      </svg>
    </span>
    <span class="words">
      <strong>晴川优品</strong>
      <small>QINGCHUAN SELECT</small>
    </span>
  </router-link>
</template>

<script setup>
defineProps({
  light: {
    type: Boolean,
    default: false,
  },
})
</script>

<style scoped>
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--brand);
  flex-shrink: 0;
}

.mark {
  display: inline-flex;
  width: 40px;
  height: 40px;
}

.mark svg {
  width: 100%;
  height: 100%;
}

.words {
  display: flex;
  flex-direction: column;
  line-height: 1.1;
}

.words strong {
  color: var(--ink);
  font-size: 21px;
  font-weight: 800;
  letter-spacing: 0.08em;
}

.words small {
  margin-top: 5px;
  color: #9a958b;
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.18em;
}

.brand.light .words strong {
  color: #f8f4ea;
}

.brand.light .words small {
  color: rgba(248, 244, 234, 0.62);
}

.brand.light {
  color: #f7f3ea;
}

.brand.light .mark path:first-of-type {
  fill: var(--brand-deep);
}

.brand.light .mark path:last-of-type {
  stroke: #f7f3ea;
}
</style>
