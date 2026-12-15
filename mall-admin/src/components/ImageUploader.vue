<template>
  <div class="image-uploader">
    <div class="preview" :style="{ aspectRatio: ratio }">
      <img
        v-if="modelValue"
        :src="resolveImage(modelValue)"
        alt="已上传图片"
        @error="handleImageError"
      />
      <div v-else class="empty">
        <el-icon><Picture /></el-icon>
        <span>暂无图片</span>
      </div>
      <button
        v-if="modelValue && clearable"
        type="button"
        class="clear-btn"
        aria-label="移除图片"
        title="移除图片"
        @click="$emit('update:modelValue', '')"
      >
        <el-icon><Close /></el-icon>
      </button>
    </div>

    <div class="upload-actions">
      <el-upload
        :action="uploadPictureURL()"
        :headers="headers"
        :data="{ type: type }"
        name="file"
        accept="image/jpeg,image/png,image/gif,image/webp"
        :show-file-list="false"
        :before-upload="beforeUpload"
        :on-success="onSuccess"
        :on-error="onError"
      >
        <el-button size="small" :loading="uploading">
          <el-icon class="el-icon--left"><Upload /></el-icon>
          {{ modelValue ? '更换图片' : '上传图片' }}
        </el-button>
      </el-upload>
      <span v-if="tip" class="tip">{{ tip }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { uploadPictureURL } from '../api'
import { useAdminStore } from '../stores/admin'
import { handleImageError, resolveImage } from '../utils/format'

defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  type: {
    type: String,
    default: 'product',
  },
  ratio: {
    type: String,
    default: '4 / 3',
  },
  tip: {
    type: String,
    default: '支持 jpg、png、webp，大小不超过 5MB',
  },
  clearable: {
    type: Boolean,
    default: true,
  },
})

const emit = defineEmits(['update:modelValue'])

const router = useRouter()
const adminStore = useAdminStore()
const uploading = ref(false)

const headers = computed(() => ({ Authorization: `Bearer ${adminStore.token}` }))

const beforeUpload = (file) => {
  const allowed = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowed.includes(file.type)) {
    ElMessage.warning('仅支持 jpg、png、gif、webp 格式的图片')
    return false
  }
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning('图片大小不能超过 5MB')
    return false
  }
  uploading.value = true
  return true
}

const onSuccess = (response) => {
  uploading.value = false
  if (!response || response.errno !== 0) {
    const message = response?.errmsg || '图片上传失败'
    ElMessage.error(message)
    if (response?.errno === 2) {
      adminStore.logout()
      router.push({ name: 'login' })
    }
    return
  }
  emit('update:modelValue', response.data.path)
}

const onError = () => {
  uploading.value = false
  ElMessage.error('图片上传失败，请确认后端服务已启动')
}
</script>

<style scoped>
.image-uploader {
  width: 100%;
}

.preview {
  position: relative;
  width: 100%;
  max-width: 250px;
  overflow: hidden;
  border: 1px solid #e9e3d8;
  border-radius: 14px;
  background: #f8f5ef;
}

.preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.empty {
  display: flex;
  width: 100%;
  height: 100%;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 8px;
  color: #b0aa9e;
  font-size: 12px;
}

.empty .el-icon {
  font-size: 28px;
}

.clear-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  display: inline-flex;
  width: 26px;
  height: 26px;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: rgba(20, 30, 25, 0.58);
  color: #fff;
  cursor: pointer;
  font-size: 13px;
}

.clear-btn:hover {
  background: rgba(20, 30, 25, 0.8);
}

.upload-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
}

.tip {
  color: #9b978d;
  font-size: 11px;
  line-height: 1.5;
}

.upload-actions :deep(.el-button) {
  margin: 0;
}
</style>
