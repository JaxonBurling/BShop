<template>
  <div class="page-shell account-page">
    <div class="container">
      <header class="account-head">
        <div>
          <p class="eyebrow">MEMBER CENTER</p>
          <h1 class="page-title">个人中心</h1>
          <p class="page-desc">管理你的个人资料、登录密码，也可以随时查看订单进度。</p>
        </div>
      </header>

      <div class="account-layout">
        <aside class="profile-card surface">
          <div class="avatar-area">
            <el-upload
              class="avatar-uploader"
              :action="uploadURL()"
              :headers="{ Authorization: `Bearer ${userStore.token}` }"
              name="file"
              accept="image/png,image/jpeg,image/gif,image/webp"
              :show-file-list="false"
              :before-upload="beforeAvatarUpload"
              :on-success="onAvatarSuccess"
              :on-error="onAvatarError"
            >
              <button
                type="button"
                class="avatar-button"
                :disabled="uploading"
                title="点击更换头像"
              >
                <span class="avatar">
                  <img
                    v-if="userStore.avatar"
                    :src="resolveImage(userStore.avatar)"
                    :alt="userStore.displayName"
                    @error="handleImageError"
                  />
                  <span v-else>{{ initial }}</span>
                </span>
                <span class="avatar-mask">
                  <el-icon><Camera /></el-icon>
                  <small>{{ uploading ? '上传中…' : '更换头像' }}</small>
                </span>
              </button>
            </el-upload>
            <h2>{{ userStore.displayName }}</h2>
            <p>@{{ userStore.user?.username || 'member' }}</p>
            <span class="join-date">加入于 {{ joinDate }}</span>
          </div>

          <div class="order-shortcuts">
            <div class="shortcut-head">
              <h3>我的订单</h3>
              <router-link :to="{ name: 'orders' }">
                全部订单
                <el-icon><ArrowRight /></el-icon>
              </router-link>
            </div>
            <div class="shortcut-grid">
              <router-link
                v-for="item in shortcutItems"
                :key="item.status"
                class="shortcut"
                :to="{ name: 'orders', query: { status: item.status } }"
              >
                <strong>{{ summary[item.status] ?? 0 }}</strong>
                <span>{{ item.label }}</span>
              </router-link>
            </div>
          </div>
        </aside>

        <div class="account-main">
          <section class="form-card surface">
            <div class="card-heading">
              <div>
                <p class="eyebrow">PROFILE</p>
                <h2>个人资料</h2>
              </div>
              <span class="card-note">用户名是登录凭证，暂不支持修改</span>
            </div>

            <el-form
              ref="profileFormRef"
              :model="profileForm"
              :rules="profileRules"
              label-position="top"
              class="account-form"
              @submit.prevent
            >
              <div class="form-grid">
                <el-form-item label="用户名">
                  <el-input
                    :model-value="userStore.user?.username || ''"
                    size="large"
                    disabled
                  >
                    <template #prefix><el-icon><User /></el-icon></template>
                  </el-input>
                </el-form-item>
                <el-form-item label="昵称" prop="nickname">
                  <el-input
                    v-model.trim="profileForm.nickname"
                    size="large"
                    maxlength="20"
                    placeholder="给自己取个好听的昵称"
                  >
                    <template #prefix><el-icon><EditPen /></el-icon></template>
                  </el-input>
                </el-form-item>
              </div>
              <el-form-item label="手机号" prop="phone">
                <el-input
                  v-model.trim="profileForm.phone"
                  size="large"
                  maxlength="20"
                  placeholder="选填，用于接收订单相关联系"
                >
                  <template #prefix><el-icon><Phone /></el-icon></template>
                </el-input>
              </el-form-item>
              <div class="form-actions">
                <el-button
                  type="primary"
                  size="large"
                  round
                  :loading="savingProfile"
                  @click="saveProfile"
                >
                  保存资料
                </el-button>
              </div>
            </el-form>
          </section>

          <section class="form-card surface">
            <div class="card-heading">
              <div>
                <p class="eyebrow">SECURITY</p>
                <h2>修改密码</h2>
              </div>
              <span class="card-note">修改成功后需要重新登录</span>
            </div>

            <el-form
              ref="passwordFormRef"
              :model="passwordForm"
              :rules="passwordRules"
              label-position="top"
              class="account-form"
              @submit.prevent
            >
              <el-form-item label="原密码" prop="old_password">
                <el-input
                  v-model="passwordForm.old_password"
                  type="password"
                  size="large"
                  show-password
                  autocomplete="current-password"
                  placeholder="请输入当前登录密码"
                >
                  <template #prefix><el-icon><Lock /></el-icon></template>
                </el-input>
              </el-form-item>
              <div class="form-grid">
                <el-form-item label="新密码" prop="new_password">
                  <el-input
                    v-model="passwordForm.new_password"
                    type="password"
                    size="large"
                    show-password
                    maxlength="32"
                    autocomplete="new-password"
                    placeholder="6~32个字符"
                  >
                    <template #prefix><el-icon><Key /></el-icon></template>
                  </el-input>
                </el-form-item>
                <el-form-item label="确认新密码" prop="confirm_password">
                  <el-input
                    v-model="passwordForm.confirm_password"
                    type="password"
                    size="large"
                    show-password
                    maxlength="32"
                    autocomplete="new-password"
                    placeholder="请再次输入新密码"
                  >
                    <template #prefix><el-icon><Key /></el-icon></template>
                  </el-input>
                </el-form-item>
              </div>
              <div class="form-actions">
                <el-button
                  type="primary"
                  size="large"
                  round
                  :loading="changingPassword"
                  @click="savePassword"
                >
                  修改密码
                </el-button>
                <el-button size="large" round @click="resetPasswordForm">重置</el-button>
              </div>
            </el-form>
          </section>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  changePassword,
  getMe,
  getOrderSummary,
  updateMe,
  uploadURL,
} from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import {
  formatDateTime,
  handleImageError,
  resolveImage,
} from '../utils/format'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const profileFormRef = ref()
const passwordFormRef = ref()
const savingProfile = ref(false)
const changingPassword = ref(false)
const uploading = ref(false)
const summary = ref({})

const profileForm = reactive({
  nickname: '',
  phone: '',
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

const shortcutItems = [
  { status: 'pending_payment', label: '待支付' },
  { status: 'pending_shipping', label: '待发货' },
  { status: 'pending_receipt', label: '待收货' },
  { status: 'completed', label: '已完成' },
]

const initial = computed(() => {
  const value = userStore.displayName || '晴'
  return value.slice(0, 1)
})

const joinDate = computed(() => {
  const value = userStore.user?.created_at
  return value ? formatDateTime(value).slice(0, 10) : '—'
})

const profileRules = {
  nickname: [
    { required: true, message: '请填写昵称', trigger: 'blur' },
    { max: 20, message: '昵称不能超过20个字符', trigger: 'blur' },
  ],
  phone: [
    {
      pattern: /^[0-9+\- ]{6,20}$/,
      message: '手机号格式不正确',
      trigger: 'blur',
    },
  ],
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入新密码'))
  } else if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的新密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 32, message: '新密码长度需为6~32个字符', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' },
  ],
}

const applyProfile = (user) => {
  profileForm.nickname = user?.nickname || ''
  profileForm.phone = user?.phone || ''
}

const loadAccount = async () => {
  try {
    const user = await getMe()
    userStore.setUser(user)
    applyProfile(user)
  } catch (error) {
    // The request interceptor handles expired or invalid sessions.
  }
  try {
    summary.value = await getOrderSummary()
  } catch (error) {
    summary.value = {}
  }
}

const beforeAvatarUpload = (file) => {
  const allowed = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowed.includes(file.type)) {
    ElMessage.warning('仅支持 jpg、png、gif、webp 格式的图片')
    return false
  }
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning('头像图片大小不能超过 5MB')
    return false
  }
  uploading.value = true
  return true
}

const onAvatarSuccess = async (response) => {
  if (!response || response.errno !== 0) {
    uploading.value = false
    const message = response?.errmsg || '头像上传失败'
    ElMessage.error(message)
    if (response?.errno === 2) {
      userStore.logout()
      router.push({ name: 'login' })
    }
    return
  }
  try {
    const user = await updateMe({ avatar: response.data.path })
    userStore.setUser(user)
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    uploading.value = false
  }
}

const onAvatarError = () => {
  uploading.value = false
  ElMessage.error('头像上传失败，请确认后端服务已启动')
}

const saveProfile = async () => {
  if (!profileFormRef.value || savingProfile.value) return
  let valid = false
  try {
    valid = await profileFormRef.value.validate()
  } catch (error) {
    return
  }
  if (!valid) return
  savingProfile.value = true
  try {
    const user = await updateMe({
      nickname: profileForm.nickname,
      phone: profileForm.phone,
    })
    userStore.setUser(user)
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    savingProfile.value = false
  }
}

const savePassword = async () => {
  if (!passwordFormRef.value || changingPassword.value) return
  let valid = false
  try {
    valid = await passwordFormRef.value.validate()
  } catch (error) {
    return
  }
  if (!valid) return
  changingPassword.value = true
  try {
    await changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password,
    })
    userStore.logout()
    cartStore.reset()
    router.replace({ name: 'login' })
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    changingPassword.value = false
  }
}

const resetPasswordForm = () => {
  passwordFormRef.value?.resetFields()
}

onMounted(loadAccount)
</script>

<style scoped>
.account-head {
  margin-bottom: 28px;
}

.account-layout {
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 26px;
  align-items: start;
}

.profile-card {
  position: sticky;
  top: 22px;
  overflow: hidden;
  padding: 28px 24px 22px;
}

.avatar-area {
  display: flex;
  align-items: center;
  flex-direction: column;
  text-align: center;
}

.avatar-uploader {
  display: block;
}

.avatar-button {
  position: relative;
  display: block;
  width: 104px;
  height: 104px;
  padding: 0;
  overflow: hidden;
  border: 0;
  border-radius: 50%;
  background: transparent;
  cursor: pointer;
}

.avatar-button:disabled {
  cursor: wait;
}

.avatar {
  display: flex;
  width: 100%;
  height: 100%;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 38px;
  font-weight: 700;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-mask {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  height: 34px;
  background: rgba(20, 58, 48, 0.7);
  color: #fff;
  font-size: 11px;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.avatar-button:hover .avatar-mask {
  opacity: 1;
}

@media (hover: none) {
  .avatar-mask {
    opacity: 1;
  }
}

.avatar-area h2 {
  margin: 16px 0 4px;
  font-size: 22px;
  letter-spacing: -0.02em;
}

.avatar-area p {
  margin: 0;
  color: #9a968d;
  font-size: 12px;
}

.join-date {
  margin-top: 10px;
  padding: 4px 10px;
  border-radius: 999px;
  background: #f6f2ea;
  color: #99958b;
  font-size: 11px;
}

.order-shortcuts {
  margin-top: 26px;
  padding-top: 22px;
  border-top: 1px solid #eee8dd;
}

.shortcut-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 14px;
}

.shortcut-head h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
}

.shortcut-head a {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: #8a928b;
  font-size: 11px;
}

.shortcut-head a:hover {
  color: var(--brand);
}

.shortcut-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.shortcut {
  display: flex;
  align-items: center;
  flex-direction: column;
  gap: 5px;
  padding: 14px 8px;
  border: 1px solid #f0ebe1;
  border-radius: 12px;
  background: #fcfaf6;
  transition: border-color 0.2s ease, background 0.2s ease, transform 0.2s ease;
}

.shortcut:hover {
  transform: translateY(-2px);
  border-color: #cadbd2;
  background: #fff;
}

.shortcut strong {
  color: var(--brand);
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 22px;
  line-height: 1.1;
}

.shortcut span {
  color: #7c857e;
  font-size: 11px;
}

.account-main {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-card {
  padding: 28px 30px 26px;
}

.card-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 22px;
}

.card-heading .eyebrow {
  margin-bottom: 6px;
}

.card-heading h2 {
  margin: 0;
  font-size: 20px;
  letter-spacing: -0.01em;
}

.card-note {
  color: #a19c91;
  font-size: 11px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 20px;
}

.account-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 12px;
}

.account-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.form-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 4px;
}

.form-actions :deep(.el-button) {
  margin: 0;
}

@media (max-width: 940px) {
  .account-layout {
    grid-template-columns: 1fr;
  }

  .profile-card {
    position: static;
  }
}

@media (max-width: 620px) {
  .form-card {
    padding: 22px 18px 20px;
  }

  .card-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .form-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
