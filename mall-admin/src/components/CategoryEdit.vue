<template>
  <div v-loading="loading" class="category-edit">
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent>
      <el-form-item label="分类名称" prop="name">
        <el-input
          v-model.trim="form.name"
          size="large"
          maxlength="40"
          show-word-limit
          placeholder="请输入分类名称"
        />
      </el-form-item>

      <el-form-item v-if="!isEditing" label="分类级别">
        <el-radio-group v-model="level" @change="onLevelChange">
          <el-radio value="1">一级分类</el-radio>
          <el-radio value="2">二级分类</el-radio>
        </el-radio-group>
        <span class="field-hint">分类最多支持两级</span>
      </el-form-item>
      <el-form-item v-else label="分类级别">
        <el-tag :type="form.pid ? 'info' : 'success'" effect="plain" round>
          {{ form.pid ? '二级分类' : '一级分类' }}
        </el-tag>
        <span class="field-hint">编辑时不可调整分类级别</span>
      </el-form-item>

      <el-form-item v-if="showParent" label="上级分类" required>
        <el-select
          v-model="form.pid"
          size="large"
          placeholder="请选择上级一级分类"
          style="width: 100%"
        >
          <el-option
            v-for="item in parentOptions"
            :key="item.id"
            :label="item.name"
            :value="item.id"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="分类图片">
        <ImageUploader
          v-model="form.picture"
          type="category"
          ratio="1 / 1"
          tip="建议上传 1:1 图片，大小不超过 5MB"
        />
      </el-form-item>
    </el-form>

    <div class="form-footer">
      <el-button @click="$emit('cancel')">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="submit">
        {{ isEditing ? '保存修改' : '新增分类' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import ImageUploader from './ImageUploader.vue'
import {
  addCategory,
  editCategory,
  getCategory,
  getCategoryList,
} from '../api'

const props = defineProps({
  id: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['success', 'cancel'])

const loading = ref(false)
const submitting = ref(false)
const formRef = ref()
const level = ref('1')
const parentOptions = ref([])

const form = reactive({
  id: 0,
  name: '',
  pid: 0,
  picture: '',
})

const rules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { max: 40, message: '分类名称不能超过40个字符', trigger: 'blur' },
  ],
}

const isEditing = computed(() => Number(props.id) > 0)

const showParent = computed(() => {
  if (isEditing.value) return Boolean(form.pid)
  return level.value === '2'
})

const onLevelChange = (value) => {
  form.pid = value === '2' ? '' : 0
}

const loadData = async () => {
  loading.value = true
  try {
    const list = await getCategoryList()
    parentOptions.value = (list || []).filter((item) => item.pid === 0)
    if (isEditing.value) {
      const data = await getCategory({ id: props.id })
      Object.assign(form, {
        id: data.id,
        name: data.name,
        pid: data.pid,
        picture: data.picture || '',
      })
    }
  } catch (error) {
    // The request interceptor already reports the error.
  } finally {
    loading.value = false
  }
}

const submit = async () => {
  if (submitting.value || !formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }
  if (showParent.value && (!form.pid || Number(form.pid) <= 0)) {
    ElMessage.warning('请选择上级一级分类')
    return
  }

  const payload = {
    name: form.name,
    pid: showParent.value ? Number(form.pid) : 0,
    picture: form.picture || '',
  }
  submitting.value = true
  try {
    if (isEditing.value) {
      await editCategory({ ...payload, id: form.id })
    } else {
      await addCategory(payload)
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
.category-edit {
  min-height: 180px;
}

.category-edit :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 12px;
}

.category-edit :deep(.el-form-item) {
  margin-bottom: 18px;
}

.field-hint {
  margin-left: 12px;
  color: #a09b91;
  font-size: 11px;
}

.form-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 8px;
  padding-top: 18px;
  border-top: 1px solid #f0ebe2;
}

.form-footer .el-button {
  margin: 0;
}
</style>
