<template>
  <div class="admin-page">
    <div class="page-top">
      <div>
        <h2>个人中心</h2>
        <p>管理管理员头像与登录密码，并查看最近一次登录信息。</p>
      </div>
    </div>

    <div class="settings-layout">
      <aside class="profile-panel panel">
        <div class="profile-head">
          <span class="eyebrow">ADMIN PROFILE</span>
          <h3>管理员资料</h3>
        </div>

        <div class="avatar-area">
          <el-upload
            :action="uploadPictureURL()"
            :headers="uploadHeaders"
            :data="{ type: 'admin_avatar' }"
            name="file"
            accept="image/jpeg,image/png,image/gif,image/webp"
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
                  v-if="adminStore.avatar"
                  :src="resolveImage(adminStore.avatar)"
                  :alt="adminStore.displayName"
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
          <strong class="profile-name">{{ adminStore.displayName }}</strong>
          <span class="role-tag">超级管理员</span>
        </div>

        <div class="profile-info">
          <div>
            <span>管理员账号</span>
            <strong>{{ adminStore.displayName }}</strong>
          </div>
          <div>
            <span>最近登录</span>
            <strong>{{ adminStore.admin.last_login_at || '—' }}</strong>
          </div>
          <div>
            <span>登录地点</span>
            <strong>{{ adminStore.admin.last_login_ip || '—' }}</strong>
          </div>
        </div>

        <p class="profile-note">
          <el-icon><InfoFilled /></el-icon>
          头像支持 jpg、png、gif、webp 格式，建议使用 1:1 图片，大小不超过 5MB。
        </p>
      </aside>

      <div class="settings-main">
        <section class="panel panel-pad password-panel">
          <div class="section-heading">
            <div>
              <span class="eyebrow">SECURITY</span>
              <h3>修改登录密码</h3>
              <p>为了账号安全，修改密码成功后需要重新登录后台。</p>
            </div>
          </div>

          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-position="top"
            class="password-form"
            @submit.prevent
          >
            <el-form-item label="原密码" prop="old_password">
              <el-input
                v-model="form.old_password"
                type="password"
                show-password
                size="large"
                autocomplete="current-password"
                placeholder="请输入当前登录密码"
              >
                <template #prefix><el-icon><Lock /></el-icon></template>
              </el-input>
            </el-form-item>
            <div class="form-grid">
              <el-form-item label="新密码" prop="new_password">
                <el-input
                  v-model="form.new_password"
                  type="password"
                  show-password
                  size="large"
                  maxlength="32"
                  autocomplete="new-password"
                  placeholder="6~32个字符"
                >
                  <template #prefix><el-icon><Key /></el-icon></template>
                </el-input>
              </el-form-item>
              <el-form-item label="确认新密码" prop="confirm_password">
                <el-input
                  v-model="form.confirm_password"
                  type="password"
                  show-password
                  size="large"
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
                :loading="submitting"
                @click="submitPassword"
              >
                保存并重新登录
              </el-button>
              <el-button size="large" @click="resetForm">重置</el-button>
            </div>
          </el-form>
        </section>

        <section class="panel panel-pad tips-panel">
          <h3>运营小贴士</h3>
          <ul>
            <li><span>01</span>新增商品前，请先在“分类管理”中创建对应的二级分类。</li>
            <li><span>02</span>商品下架后，前台商城不再展示，但历史订单中的商品快照仍然保留。</li>
            <li><span>03</span>待发货订单发货后，会员可以在订单详情页确认收货。</li>
            <li><span>04</span>本系统为课程设计演示项目，支付为模拟支付，不会产生真实交易。</li>
          </ul>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  changeAdminAvatar,
  changeAdminPassword,
  getAdmin,
  uploadPictureURL,
} from '../api'
import { useAdminStore } from '../stores/admin'
import { handleImageError, resolveImage } from '../utils/format'

const router = useRouter()
const adminStore = useAdminStore()

const formRef = ref()
const uploading = ref(false)
const submitting = ref(false)

const form = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

const initial = computed(() => (adminStore.displayName || '管').slice(0, 1).toUpperCase())
const uploadHeaders = computed(() => ({ Authorization: `Bearer ${adminStore.token}` }))

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入新密码'))
  } else if (value !== form.new_password) {
    callback(new Error('两次输入的新密码不一致'))
  } else {
    callback()
  }
}

const rules = {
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

const loadAdmin = async () => {
  try {
    const data = await getAdmin()
    adminStore.setAdmin(data)
  } catch (error) {
    // The request interceptor handles invalid sessions.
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
    ElMessage.error(response?.errmsg || '头像上传失败')
    if (response?.errno === 2) {
      adminStore.logout()
      router.push({ name: 'login' })
    }
    return
  }
  try {
    const updated = await changeAdminAvatar({ avatar: response.data.path })
    adminStore.setAdmin(updated)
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

const submitPassword = async () => {
  if (submitting.value || !formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }
  submitting.value = true
  try {
    await changeAdminPassword({
      old_password: form.old_password,
      new_password: form.new_password,
    })
    adminStore.logout()
    await router.replace({ name: 'login' })
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    submitting.value = false
  }
}

const resetForm = () => {
  formRef.value?.resetFields()
}

onMounted(loadAdmin)
</script>

<style scoped>
.eyebrow {
  color: var(--accent);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.18em;
}

.settings-layout {
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.profile-panel {
  padding: 26px 24px 22px;
}

.profile-head h3 {
  margin: 6px 0 0;
  font-size: 18px;
  letter-spacing: -0.01em;
}

.avatar-area {
  display: flex;
  align-items: center;
  flex-direction: column;
  padding: 26px 0 20px;
}

.avatar-button {
  position: relative;
  display: block;
  width: 96px;
  height: 96px;
  padding: 0;
  overflow: hidden;
  border: 0;
  border-radius: 50%;
  background: transparent;
  cursor: pointer;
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
  font-size: 32px;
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
  height: 32px;
  background: rgba(20, 58, 48, 0.72);
  color: #fff;
  font-size: 10px;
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

.profile-name {
  margin-top: 14px;
  color: #2f3b35;
  font-size: 18px;
  font-weight: 700;
}

.role-tag {
  margin-top: 8px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.06em;
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 18px 0;
  border-top: 1px solid #f0ebe2;
  border-bottom: 1px solid #f0ebe2;
}

.profile-info > div {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
}

.profile-info span {
  flex-shrink: 0;
  color: #9c978d;
  font-size: 12px;
}

.profile-info strong {
  color: #4a564f;
  font-size: 12px;
  font-weight: 500;
  text-align: right;
  overflow-wrap: anywhere;
}

.profile-note {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin: 16px 0 0;
  color: #9c978d;
  font-size: 11px;
  line-height: 1.7;
}

.profile-note .el-icon {
  flex-shrink: 0;
  margin-top: 2px;
  color: #b7a895;
}

.settings-main {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-heading h3 {
  margin: 6px 0 0;
  font-size: 18px;
  letter-spacing: -0.01em;
}

.section-heading p {
  margin: 7px 0 0;
  color: #8b928c;
  font-size: 12px;
  line-height: 1.7;
}

.password-form {
  margin-top: 22px;
}

.password-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 12px;
}

.password-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 18px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 4px;
}

.form-actions .el-button {
  margin: 0;
}

.tips-panel h3 {
  margin: 0 0 14px;
  font-size: 15px;
  font-weight: 700;
}

.tips-panel ul {
  display: flex;
  flex-direction: column;
  gap: 11px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.tips-panel li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  color: #7e8780;
  font-size: 12px;
  line-height: 1.7;
}

.tips-panel li span {
  flex-shrink: 0;
  color: #c8a37f;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 11px;
  font-weight: 700;
}

@media (max-width: 960px) {
  .settings-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .form-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
