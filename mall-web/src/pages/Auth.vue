<template>
  <div class="auth-page">
    <aside class="auth-visual">
      <div class="visual-top">
        <BrandLogo light />
      </div>

      <div class="visual-copy">
        <p class="eyebrow light">QINGCHUAN SELECT</p>
        <h2>
          把日常，
          <br />
          过成喜欢的样子。
        </h2>
        <p class="visual-lead">
          从一只杯子、一盏灯，到一件舒服的卫衣。认真挑选的小物，会在日复一日里，慢慢成为生活的一部分。
        </p>
        <div class="visual-points">
          <span><el-icon><CircleCheck /></el-icon>认真选品</span>
          <span><el-icon><CircleCheck /></el-icon>全场包邮</span>
          <span><el-icon><CircleCheck /></el-icon>7天无理由退换</span>
        </div>
      </div>

      <p class="visual-foot">© {{ year }} 晴川优品 · 电商系统课程设计作品</p>
    </aside>

    <main class="auth-main">
      <header class="auth-top">
        <BrandLogo />
        <router-link class="home-link" to="/">
          返回首页
          <el-icon><ArrowRight /></el-icon>
        </router-link>
      </header>

      <div class="auth-card">
        <div class="auth-tabs" role="tablist">
          <router-link
            class="auth-tab"
            :class="{ active: isLogin }"
            :to="{ name: 'login', query: tabQuery }"
          >
            登录
          </router-link>
          <router-link
            class="auth-tab"
            :class="{ active: !isLogin }"
            :to="{ name: 'register', query: tabQuery }"
          >
            注册
          </router-link>
        </div>

        <template v-if="isLogin">
          <div class="auth-heading">
            <p class="eyebrow">WELCOME BACK</p>
            <h1>欢迎回来</h1>
            <p>登录后继续你的选物清单，查看订单与购物车。</p>
          </div>

          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            class="auth-form"
            @submit.prevent="submit"
          >
            <el-form-item prop="username">
              <el-input
                v-model.trim="loginForm.username"
                size="large"
                maxlength="20"
                autocomplete="username"
                placeholder="请输入用户名"
              >
                <template #prefix><el-icon><User /></el-icon></template>
              </el-input>
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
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
              登录
              <el-icon v-if="!loading" class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
          </el-form>

          <p class="switch-line">
            还没有账号？
            <router-link :to="{ name: 'register', query: tabQuery }">立即注册</router-link>
          </p>
        </template>

        <template v-else>
          <div class="auth-heading">
            <p class="eyebrow">JOIN US</p>
            <h1>加入晴川优品</h1>
            <p>注册一个账号，把喜欢的生活好物带回家。</p>
          </div>

          <el-form
            ref="registerFormRef"
            :model="registerForm"
            :rules="registerRules"
            class="auth-form"
            @submit.prevent="submit"
          >
            <div class="register-grid">
              <el-form-item prop="username">
                <el-input
                  v-model.trim="registerForm.username"
                  size="large"
                  maxlength="20"
                  autocomplete="username"
                  placeholder="用户名（3~20位字母数字）"
                >
                  <template #prefix><el-icon><User /></el-icon></template>
                </el-input>
              </el-form-item>
              <el-form-item prop="nickname">
                <el-input
                  v-model.trim="registerForm.nickname"
                  size="large"
                  maxlength="20"
                  placeholder="昵称（选填）"
                >
                  <template #prefix><el-icon><EditPen /></el-icon></template>
                </el-input>
              </el-form-item>
            </div>
            <el-form-item prop="phone">
              <el-input
                v-model.trim="registerForm.phone"
                size="large"
                maxlength="20"
                autocomplete="tel"
                placeholder="手机号（选填）"
              >
                <template #prefix><el-icon><Phone /></el-icon></template>
              </el-input>
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                size="large"
                show-password
                maxlength="32"
                autocomplete="new-password"
                placeholder="密码（6~32个字符）"
              >
                <template #prefix><el-icon><Lock /></el-icon></template>
              </el-input>
            </el-form-item>
            <el-form-item prop="confirm_password">
              <el-input
                v-model="registerForm.confirm_password"
                type="password"
                size="large"
                show-password
                maxlength="32"
                autocomplete="new-password"
                placeholder="请再次输入密码"
              >
                <template #prefix><el-icon><Key /></el-icon></template>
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
              注册并登录
              <el-icon v-if="!loading" class="el-icon--right"><ArrowRight /></el-icon>
            </el-button>
          </el-form>

          <p class="switch-line">
            已经有账号了？
            <router-link :to="{ name: 'login', query: tabQuery }">直接登录</router-link>
          </p>
        </template>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, nextTick, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BrandLogo from '../components/BrandLogo.vue'
import { login, register } from '../api'
import { useUserStore } from '../stores/user'

const props = defineProps({
  mode: {
    type: String,
    default: 'login',
  },
})

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const year = new Date().getFullYear()
const loading = ref(false)
const loginFormRef = ref()
const registerFormRef = ref()

const isLogin = computed(() => props.mode === 'login')

const tabQuery = computed(() =>
  route.query.redirect ? { redirect: route.query.redirect } : {}
)

const loginForm = reactive({
  username: '',
  password: '',
})

const registerForm = reactive({
  username: '',
  nickname: '',
  phone: '',
  password: '',
  confirm_password: '',
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    {
      pattern: /^[A-Za-z0-9_]{3,20}$/,
      message: '用户名需为3~20位字母、数字或下划线',
      trigger: 'blur',
    },
  ],
  nickname: [{ max: 20, message: '昵称不能超过20个字符', trigger: 'blur' }],
  phone: [
    {
      pattern: /^[0-9+\- ]{6,20}$/,
      message: '手机号格式不正确',
      trigger: 'blur',
    },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 32, message: '密码长度需为6~32个字符', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' },
  ],
}

const resolvedRedirect = () => {
  const redirect = route.query.redirect
  if (
    typeof redirect === 'string' &&
    redirect.startsWith('/') &&
    !redirect.startsWith('//')
  ) {
    return redirect
  }
  return '/'
}

const submit = async () => {
  if (loading.value) return
  const formRef = isLogin.value ? loginFormRef.value : registerFormRef.value
  if (!formRef) return
  try {
    await formRef.validate()
  } catch (error) {
    return
  }

  loading.value = true
  try {
    let data
    if (isLogin.value) {
      data = await login({
        username: loginForm.username,
        password: loginForm.password,
      })
    } else {
      data = await register({
        username: registerForm.username,
        nickname: registerForm.nickname,
        phone: registerForm.phone,
        password: registerForm.password,
      })
    }
    userStore.setAuth(data)
    await router.replace(resolvedRedirect())
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    loading.value = false
  }
}

const clearValidation = () => {
  nextTick(() => {
    loginFormRef.value?.clearValidate()
    registerFormRef.value?.clearValidate()
  })
}

// Both routes reuse this component, so clear stale validation errors on tab switch.
watch(isLogin, clearValidation)
</script>

<style scoped>
.auth-page {
  display: grid;
  min-height: 100vh;
  grid-template-columns: minmax(420px, 0.92fr) minmax(0, 1.08fr);
  background: var(--bg);
}

.auth-visual {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
  min-height: 100vh;
  padding: 34px 46px 30px;
  background:
    linear-gradient(180deg, rgba(13, 42, 34, 0.5) 0%, rgba(13, 42, 34, 0.3) 42%, rgba(13, 42, 34, 0.88) 100%),
    url('/images/hero.jpg') center / cover no-repeat;
  color: #f7f3ea;
}

.visual-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.home-link-light {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: rgba(247, 243, 234, 0.78);
  font-size: 12px;
  transition: color 0.2s ease;
}

.home-link-light:hover {
  color: #fff;
}

.visual-copy {
  max-width: 480px;
  margin: auto 0;
  padding: 30px 0;
}

.visual-copy .eyebrow.light {
  color: #e5b08d;
}

.visual-copy h2 {
  margin: 0 0 22px;
  font-size: clamp(38px, 4.2vw, 58px);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1.22;
}

.visual-lead {
  margin: 0 0 28px;
  color: rgba(247, 243, 234, 0.74);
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
}

.visual-foot {
  margin: 0;
  color: rgba(247, 243, 234, 0.44);
  font-size: 11px;
}

.auth-main {
  display: flex;
  flex-direction: column;
  padding: 28px 48px 40px;
}

.auth-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.auth-top > .brand {
  display: none;
}

.home-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-left: auto;
  color: #7b857e;
  font-size: 12px;
  transition: color 0.2s ease;
}

.home-link:hover {
  color: var(--brand);
}

.auth-card {
  width: min(440px, 100%);
  margin: auto;
  padding: 4px 0;
}

.auth-tabs {
  display: inline-flex;
  padding: 4px;
  margin-bottom: 30px;
  border-radius: 999px;
  background: #ebe6dc;
}

.auth-tab {
  min-width: 78px;
  padding: 8px 18px;
  border-radius: 999px;
  color: #7e857e;
  font-size: 13px;
  text-align: center;
  transition: all 0.2s ease;
}

.auth-tab.active {
  background: #fff;
  box-shadow: 0 4px 12px rgba(31, 42, 36, 0.08);
  color: var(--brand);
  font-weight: 600;
}

.auth-heading .eyebrow {
  margin-bottom: 8px;
}

.auth-heading h1 {
  margin: 0;
  font-size: clamp(28px, 3vw, 36px);
  font-weight: 700;
  letter-spacing: -0.03em;
}

.auth-heading p:last-child {
  margin: 10px 0 0;
  color: #858d86;
  font-size: 13px;
  line-height: 1.7;
}

.auth-form {
  margin-top: 28px;
}

.auth-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.auth-form :deep(.el-input__wrapper) {
  min-height: 48px;
  padding: 1px 14px;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 0 0 1px #e3ddd2 inset;
}

.auth-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px var(--brand) inset, 0 0 0 4px rgba(31, 92, 74, 0.07);
}

.auth-form :deep(.el-input__inner) {
  font-size: 13px;
}

.auth-form :deep(.el-input__prefix) {
  color: #a29d92;
}

.register-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 12px;
}

.submit-btn {
  width: 100%;
  height: 48px;
  margin-top: 6px;
}

.switch-line {
  margin: 24px 0 0;
  color: #8c938d;
  font-size: 12px;
  text-align: center;
}

.switch-line a {
  margin-left: 3px;
  color: var(--brand);
  font-weight: 600;
}

.switch-line a:hover {
  color: var(--accent);
}

@media (max-width: 960px) {
  .auth-page {
    grid-template-columns: 1fr;
  }

  .auth-visual {
    display: none;
  }

  .auth-main {
    padding: 24px 24px 36px;
    min-height: 100vh;
  }

  .auth-top > .brand {
    display: inline-flex;
  }

  .auth-card {
    margin: 40px auto;
  }
}

@media (max-width: 520px) {
  .auth-main {
    padding: 20px 18px 30px;
  }

  .auth-card {
    margin: 30px auto;
  }

  .register-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
