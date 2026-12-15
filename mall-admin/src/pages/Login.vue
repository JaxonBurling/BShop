<template>
  <div class="login-page">
    <aside class="login-visual">
      <div class="visual-top">
        <BrandLogo light />
        <span class="visual-tag">运营管理后台</span>
      </div>

      <div class="visual-copy">
        <p class="eyebrow">OPERATION CONSOLE</p>
        <h2>
          认真经营，
          <br />
          每一件好物。
        </h2>
        <p class="visual-lead">
          从商品上架、库存维护到订单发货，把琐碎的运营工作收拢在一个清晰、安静的后台里。
        </p>
        <div class="visual-points">
          <span><el-icon><DataLine /></el-icon>真实数据统计</span>
          <span><el-icon><Goods /></el-icon>商品与分类管理</span>
          <span><el-icon><Tickets /></el-icon>订单全流程跟进</span>
        </div>
      </div>

      <p class="visual-foot">© {{ year }} 晴川优品 · 电商系统课程设计作品</p>
    </aside>

    <main class="login-main">
      <div class="mobile-brand">
        <BrandLogo />
        <span class="visual-tag dark">运营管理后台</span>
      </div>

      <div class="login-card">
        <p class="eyebrow">ADMIN LOGIN</p>
        <h1>登录运营后台</h1>
        <p class="login-desc">使用管理员账号登录，管理商品、订单与会员。</p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="login-form"
          @submit.prevent="submit"
        >
          <el-form-item prop="username">
            <el-input
              v-model.trim="form.username"
              size="large"
              maxlength="32"
              autocomplete="username"
              placeholder="请输入管理员用户名"
            >
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              size="large"
              show-password
              autocomplete="current-password"
              placeholder="请输入密码"
            >
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-button
            type="primary"
            size="large"
            round
            class="submit-btn"
            native-type="submit"
            :loading="loading"
          >
            登录后台
            <el-icon v-if="!loading" class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </el-form>

        <a class="store-link" :href="config.storeURL" target="_blank" rel="noopener">
          <el-icon><Shop /></el-icon>
          前往前台商城
          <el-icon><TopRight /></el-icon>
        </a>
      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BrandLogo from '../components/BrandLogo.vue'
import config from '../config'
import { login } from '../api'
import { useAdminStore } from '../stores/admin'

const route = useRoute()
const router = useRouter()
const adminStore = useAdminStore()

const year = new Date().getFullYear()
const loading = ref(false)
const formRef = ref()

const form = reactive({
  username: '',
  password: '',
})

const rules = {
  username: [{ required: true, message: '请输入管理员用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const resolvedRedirect = () => {
  const redirect = route.query.redirect
  if (typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')) {
    return redirect
  }
  return '/dashboard'
}

const submit = async () => {
  if (loading.value || !formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }
  loading.value = true
  try {
    const data = await login({
      username: form.username,
      password: form.password,
    })
    adminStore.setAuth(data)
    await router.replace(resolvedRedirect())
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    loading.value = false
  }
}

</script>

<style scoped>
.login-page {
  display: grid;
  min-height: 100vh;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  background: var(--page-bg);
}

.login-visual {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
  min-height: 100vh;
  padding: 34px 46px 30px;
  background:
    linear-gradient(180deg, rgba(13, 42, 34, 0.64) 0%, rgba(13, 42, 34, 0.4) 44%, rgba(13, 42, 34, 0.92) 100%),
    url('/images/hero.jpg') center / cover no-repeat;
  color: #f7f3ea;
}

.visual-top {
  display: flex;
  align-items: center;
  gap: 14px;
}

.visual-tag {
  padding: 4px 10px;
  border: 1px solid rgba(247, 243, 234, 0.24);
  border-radius: 999px;
  color: rgba(247, 243, 234, 0.68);
  font-size: 10px;
  letter-spacing: 0.1em;
}

.visual-tag.dark {
  border-color: #ddd5c8;
  color: #7d857e;
}

.visual-copy {
  max-width: 500px;
  margin: auto 0;
  padding: 30px 0;
}

.eyebrow {
  margin: 0 0 16px;
  color: #e4b08c;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.22em;
  text-transform: uppercase;
}

.visual-copy h2 {
  margin: 0 0 22px;
  font-size: clamp(42px, 5vw, 64px);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1.2;
}

.visual-lead {
  margin: 0 0 28px;
  color: rgba(247, 243, 234, 0.72);
  font-size: 14px;
  line-height: 1.95;
}

.visual-points {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 22px;
  color: rgba(247, 243, 234, 0.82);
  font-size: 12px;
}

.visual-points span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.visual-points .el-icon {
  color: #e5b08d;
  font-size: 15px;
}

.visual-foot {
  margin: 0;
  color: rgba(247, 243, 234, 0.42);
  font-size: 11px;
}

.login-main {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
}

.mobile-brand {
  display: none;
}

.login-card {
  width: min(420px, 100%);
  padding: 38px 36px 32px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: #fff;
  box-shadow: 0 30px 70px rgba(31, 42, 36, 0.09);
}

.login-card > .eyebrow {
  margin-bottom: 10px;
  color: var(--accent);
}

.login-card h1 {
  margin: 0;
  font-size: clamp(25px, 2.6vw, 32px);
  font-weight: 700;
  letter-spacing: -0.03em;
}

.login-desc {
  margin: 10px 0 0;
  color: #879088;
  font-size: 13px;
  line-height: 1.7;
}

.login-form {
  margin-top: 28px;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 48px;
  padding: 1px 14px;
  border-radius: 12px;
  background: #fbf9f5;
  box-shadow: 0 0 0 1px #e5dfd4 inset;
}

.login-form :deep(.el-input__wrapper.is-focus) {
  background: #fff;
  box-shadow: 0 0 0 1px var(--brand) inset, 0 0 0 4px rgba(31, 92, 74, 0.07);
}

.login-form :deep(.el-input__prefix) {
  color: #a29d92;
}

.submit-btn {
  width: 100%;
  height: 48px;
  margin-top: 6px;
}

.store-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  width: 100%;
  margin-top: 24px;
  color: #8b928c;
  font-size: 12px;
  transition: color 0.2s ease;
}

.store-link:hover {
  color: var(--brand);
}

@media (max-width: 960px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .login-visual {
    display: none;
  }

  .login-main {
    flex-direction: column;
    padding: 30px 20px;
  }

  .mobile-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 36px;
  }

  .login-card {
    padding: 30px 24px 26px;
  }
}
</style>
