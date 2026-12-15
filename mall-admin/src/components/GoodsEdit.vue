<template>
  <div v-loading="loading" class="goods-edit">
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent>
      <el-form-item label="商品名称" prop="name">
        <el-input
          v-model.trim="form.name"
          maxlength="100"
          show-word-limit
          placeholder="请输入商品名称"
        />
      </el-form-item>

      <el-form-item label="商品副标题" prop="subtitle">
        <el-input
          v-model.trim="form.subtitle"
          maxlength="160"
          show-word-limit
          placeholder="一句话描述商品卖点（选填）"
        />
      </el-form-item>

      <div class="form-grid grid-2">
        <el-form-item label="商品分类" prop="category_id">
          <el-select
            v-model="form.category_id"
            placeholder="请选择二级分类"
            style="width: 100%"
          >
            <el-option-group
              v-for="group in categoryGroups"
              :key="group.id"
              :label="group.name"
            >
              <el-option
                v-for="child in group.children"
                :key="child.id"
                :label="child.name"
                :value="child.id"
              />
            </el-option-group>
          </el-select>
          <p v-if="!hasLeafCategory" class="field-warning">
            暂无可用二级分类，请先到“分类管理”中创建。
          </p>
        </el-form-item>

        <el-form-item label="商品规格" prop="spec">
          <el-input
            v-model.trim="form.spec"
            maxlength="120"
            placeholder="例如：颜色 / 尺寸 / 材质"
          />
        </el-form-item>
      </div>

      <div class="form-grid grid-3">
        <el-form-item label="销售价（元）" prop="price">
          <el-input-number
            v-model="form.price"
            :min="0.01"
            :max="99999999"
            :precision="2"
            :step="1"
            controls-position="right"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="划线价（元）" prop="original_price">
          <el-input-number
            v-model="form.original_price"
            :min="0"
            :max="99999999"
            :precision="2"
            :step="1"
            controls-position="right"
            style="width: 100%"
            placeholder="选填"
          />
        </el-form-item>
        <el-form-item label="库存" prop="stock">
          <el-input-number
            v-model="form.stock"
            :min="0"
            :max="999999"
            :precision="0"
            :step="1"
            controls-position="right"
            style="width: 100%"
          />
        </el-form-item>
      </div>

      <div class="form-grid image-grid">
        <el-form-item label="商品主图">
          <ImageUploader
            v-model="form.picture"
            type="product"
            ratio="1 / 1"
            tip="建议 1:1 图片，大小不超过 5MB"
          />
        </el-form-item>

        <el-form-item label="商品相册">
          <div class="album-list">
            <div v-for="(image, index) in form.album" :key="image" class="album-item">
              <img :src="resolveImage(image)" :alt="`相册图片${index + 1}`" />
              <button
                type="button"
                aria-label="移除相册图片"
                @click="form.album.splice(index, 1)"
              >
                <el-icon><Close /></el-icon>
              </button>
            </div>
            <el-upload
              v-if="form.album.length < 6"
              :action="uploadPictureURL()"
              :headers="uploadHeaders"
              :data="{ type: 'product' }"
              name="file"
              accept="image/jpeg,image/png,image/gif,image/webp"
              :show-file-list="false"
              :before-upload="beforeAlbumUpload"
              :on-success="onAlbumSuccess"
              :on-error="onAlbumError"
            >
              <button
                type="button"
                class="album-add"
                :disabled="uploadingAlbum"
              >
                <el-icon><Plus /></el-icon>
                <span>{{ uploadingAlbum ? '上传中…' : '添加图片' }}</span>
              </button>
            </el-upload>
          </div>
          <p class="tip">最多 6 张，详情页会展示为可切换图集。</p>
        </el-form-item>
      </div>

      <el-form-item label="商品详情" prop="description">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="5"
          maxlength="5000"
          show-word-limit
          resize="vertical"
          placeholder="请输入商品介绍，换行后会在详情页分段展示"
        />
      </el-form-item>

      <el-form-item label="上架状态">
        <el-switch v-model="form.on_sale" active-text="立即上架" inactive-text="暂不上架" />
        <span class="field-hint">下架后前台将不再展示该商品</span>
      </el-form-item>
    </el-form>

    <div class="form-footer">
      <el-button @click="$emit('cancel')">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="submit">
        {{ isEditing ? '保存修改' : '新增商品' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import ImageUploader from './ImageUploader.vue'
import {
  addGoods,
  editGoods,
  getCategoryList,
  getGoods,
  uploadPictureURL,
} from '../api'
import { useAdminStore } from '../stores/admin'
import { resolveImage } from '../utils/format'

const props = defineProps({
  id: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['success', 'cancel'])

const router = useRouter()
const adminStore = useAdminStore()

const loading = ref(false)
const submitting = ref(false)
const uploadingAlbum = ref(false)
const formRef = ref()
const categories = ref([])

const form = reactive({
  id: 0,
  name: '',
  subtitle: '',
  category_id: null,
  price: null,
  original_price: null,
  stock: 0,
  spec: '',
  picture: '',
  album: [],
  description: '',
  on_sale: true,
})

const isEditing = computed(() => Number(props.id) > 0)

const categoryGroups = computed(() =>
  categories.value
    .filter((item) => item.pid === 0)
    .map((parent) => ({
      ...parent,
      children: categories.value.filter((child) => child.pid === parent.id),
    }))
)

const hasLeafCategory = computed(() =>
  categoryGroups.value.some((group) => group.children.length > 0)
)

const uploadHeaders = computed(() => ({ Authorization: `Bearer ${adminStore.token}` }))

const validatePrice = (rule, value, callback) => {
  if (value === null || value === undefined || value === '') {
    callback(new Error('请输入销售价'))
  } else if (Number(value) <= 0) {
    callback(new Error('销售价必须大于 0'))
  } else {
    callback()
  }
}

const validateOriginalPrice = (rule, value, callback) => {
  if (value === null || value === undefined || value === '') {
    callback()
    return
  }
  if (Number(value) < 0) {
    callback(new Error('划线价不能小于 0'))
    return
  }
  if (form.price !== null && form.price !== undefined && Number(value) < Number(form.price)) {
    callback(new Error('划线价不能低于销售价'))
    return
  }
  callback()
}

const rules = {
  name: [
    { required: true, message: '请输入商品名称', trigger: 'blur' },
    { max: 100, message: '商品名称不能超过100个字符', trigger: 'blur' },
  ],
  category_id: [{ required: true, message: '请选择商品分类', trigger: 'change' }],
  price: [{ required: true, validator: validatePrice, trigger: 'blur' }],
  original_price: [{ validator: validateOriginalPrice, trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存数量', trigger: 'blur' }],
  description: [{ required: true, message: '请填写商品详情', trigger: 'blur' }],
}

const loadData = async () => {
  loading.value = true
  try {
    categories.value = (await getCategoryList()) || []
    if (isEditing.value) {
      const data = await getGoods({ id: props.id })
      Object.assign(form, {
        id: data.id,
        name: data.name || '',
        subtitle: data.subtitle || '',
        category_id: data.category_id,
        price: data.price,
        original_price: data.original_price ?? null,
        stock: data.stock,
        spec: data.spec || '',
        picture: data.picture || '',
        album: Array.isArray(data.album) ? [...data.album] : [],
        description: data.description || '',
        on_sale: Boolean(data.on_sale),
      })
    }
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    loading.value = false
  }
}

const beforeAlbumUpload = (file) => {
  if (form.album.length >= 6) {
    ElMessage.warning('商品相册最多上传 6 张图片')
    return false
  }
  const allowed = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowed.includes(file.type)) {
    ElMessage.warning('仅支持 jpg、png、gif、webp 格式的图片')
    return false
  }
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning('图片大小不能超过 5MB')
    return false
  }
  uploadingAlbum.value = true
  return true
}

const onAlbumSuccess = (response) => {
  uploadingAlbum.value = false
  if (!response || response.errno !== 0) {
    const message = response?.errmsg || '图片上传失败'
    ElMessage.error(message)
    if (response?.errno === 2) {
      adminStore.logout()
      router.push({ name: 'login' })
    }
    return
  }
  if (form.album.length < 6) {
    form.album.push(response.data.path)
  }
}

const onAlbumError = () => {
  uploadingAlbum.value = false
  ElMessage.error('图片上传失败，请确认后端服务已启动')
}

const submit = async () => {
  if (submitting.value || !formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }
  const payload = {
    name: form.name,
    subtitle: form.subtitle || '',
    category_id: form.category_id,
    price: form.price,
    original_price:
      form.original_price === null || form.original_price === undefined || form.original_price === ''
        ? null
        : form.original_price,
    stock: form.stock,
    spec: form.spec || '',
    picture: form.picture || '',
    album: form.album,
    description: form.description,
    on_sale: form.on_sale,
  }
  submitting.value = true
  try {
    if (isEditing.value) {
      await editGoods({ ...payload, id: form.id })
    } else {
      await addGoods(payload)
    }
    emit('success')
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    submitting.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.goods-edit {
  min-height: 260px;
}

.goods-edit :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 12px;
}

.goods-edit :deep(.el-form-item) {
  margin-bottom: 17px;
}

.form-grid {
  display: grid;
  gap: 0 16px;
}

.grid-2 {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.grid-3 {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.image-grid {
  grid-template-columns: minmax(230px, 0.8fr) minmax(0, 1.2fr);
  gap: 20px;
}

.album-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.album-item {
  position: relative;
  width: 74px;
  height: 74px;
  overflow: hidden;
  border: 1px solid #e8e2d7;
  border-radius: 10px;
  background: #f6f2eb;
}

.album-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.album-item button {
  position: absolute;
  top: 3px;
  right: 3px;
  display: inline-flex;
  width: 20px;
  height: 20px;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: rgba(25, 35, 30, 0.65);
  color: #fff;
  cursor: pointer;
  font-size: 11px;
}

.album-add {
  display: flex;
  width: 74px;
  height: 74px;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 4px;
  padding: 0;
  border: 1px dashed #cfc6b7;
  border-radius: 10px;
  background: #fbf8f2;
  color: #968e80;
  cursor: pointer;
  font-size: 11px;
}

.album-add:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.album-add:disabled {
  cursor: wait;
  opacity: 0.7;
}

.album-add .el-icon {
  font-size: 17px;
}

.tip {
  margin: 8px 0 0;
  color: #a19c92;
  font-size: 11px;
  line-height: 1.5;
}

.field-hint {
  margin-left: 12px;
  color: #9c978d;
  font-size: 11px;
}

.field-warning {
  margin: 5px 0 0;
  color: #c17b4e;
  font-size: 11px;
  line-height: 1.5;
}

.form-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 18px;
  border-top: 1px solid #f0ebe2;
}

.form-footer .el-button {
  margin: 0;
}

@media (max-width: 640px) {
  .grid-2,
  .grid-3,
  .image-grid {
    grid-template-columns: 1fr;
  }
}
</style>
