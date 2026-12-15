<template>
  <div class="admin-page">
    <div class="page-top">
      <div>
        <h2>分类管理</h2>
        <p>维护两级商品分类。一级分类会展示在前台导航和首页，二级分类用于归放具体商品。</p>
      </div>
      <el-button type="primary" size="large" @click="openAdd">
        <el-icon class="el-icon--left"><Plus /></el-icon>新增分类
      </el-button>
    </div>

    <div class="panel table-panel">
      <div class="toolbar">
        <div class="toolbar-left">
          <span class="category-tip">
            <el-icon><InfoFilled /></el-icon>
            一级分类下存在二级分类或商品时，需要先处理子项才能删除。
          </span>
        </div>
        <div class="toolbar-right">
          <el-button :loading="loading" @click="loadCategoryList">
            <el-icon class="el-icon--left"><Refresh /></el-icon>刷新
          </el-button>
        </div>
      </div>

      <div class="table-wrap">
        <el-table
          v-loading="loading"
          :data="tableData"
          row-key="id"
          :tree-props="{ children: 'children' }"
          default-expand-all
        >
          <el-table-column label="分类名称" min-width="250">
            <template #default="{ row }">
              <div class="category-cell">
                <span class="category-icon" :class="{ child: row.pid !== 0 }">
                  <el-icon><FolderOpened /></el-icon>
                </span>
                <strong>{{ row.name }}</strong>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="分类级别" width="120">
            <template #default="{ row }">
              <el-tag :type="row.pid === 0 ? 'success' : 'info'" effect="plain" round>
                {{ row.pid === 0 ? '一级分类' : '二级分类' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="分类编号" width="110">
            <template #default="{ row }">
              <span class="category-id">#{{ row.id }}</span>
            </template>
          </el-table-column>
          <el-table-column label="分类图片" width="130">
            <template #default="{ row }">
              <el-image
                v-if="row.picture"
                class="category-image"
                :src="resolveImage(row.picture)"
                :preview-src-list="[resolveImage(row.picture)]"
                preview-teleported
                fit="cover"
              >
                <template #error>
                  <img class="category-placeholder" src="/images/placeholder.svg" alt="暂无图片" />
                </template>
              </el-image>
              <span v-else class="no-image">暂无图片</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
              <el-button link type="danger" @click="delRow(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="editingId ? '编辑分类' : '新增分类'"
      width="560px"
      top="7vh"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <CategoryEdit
        :key="dialogKey"
        :id="editingId"
        @success="onEditSuccess"
        @cancel="dialogVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import CategoryEdit from '../components/CategoryEdit.vue'
import { delCategory, getCategoryList } from '../api'
import { resolveImage } from '../utils/format'

const tableData = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const dialogKey = ref(0)
const editingId = ref(0)

const convertToTree = (data) => {
  const treeData = []
  const map = {}
  for (const item of data || []) {
    map[item.id] = { ...item, children: [] }
  }
  for (const item of data || []) {
    const node = map[item.id]
    if (item.pid === 0) {
      treeData.push(node)
    } else {
      const parent = map[item.pid]
      if (parent) parent.children.push(node)
    }
  }
  return treeData
}

const loadCategoryList = async () => {
  loading.value = true
  try {
    const data = await getCategoryList()
    tableData.value = convertToTree(data)
  } catch (error) {
    tableData.value = []
  } finally {
    loading.value = false
  }
}

const openAdd = () => {
  editingId.value = 0
  dialogKey.value += 1
  dialogVisible.value = true
}

const openEdit = (row) => {
  editingId.value = row.id
  dialogKey.value += 1
  dialogVisible.value = true
}

const onEditSuccess = () => {
  dialogVisible.value = false
  loadCategoryList()
}

const delRow = async (row) => {
  if (row.pid === 0 && row.children?.length) {
    ElMessage.warning('该分类下存在二级分类，请先删除二级分类')
    return
  }
  try {
    await ElMessageBox.confirm(`确定要删除分类「${row.name}」吗？`, '删除分类', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await delCategory({ id: row.id })
    await loadCategoryList()
  } catch (error) {
    // Cancelled by the user, or an API error already reported by the interceptor.
  }
}

onMounted(loadCategoryList)
</script>

<style scoped>
.category-tip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #98948a;
  font-size: 12px;
}

.category-tip .el-icon {
  color: #b6a892;
}

.category-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.category-icon {
  display: inline-flex;
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 14px;
}

.category-icon.child {
  background: #f6f1e7;
  color: #b39472;
}

.category-cell strong {
  color: #344039;
  font-weight: 600;
}

.category-id {
  color: #9a958b;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 12px;
}

.category-image {
  width: 52px;
  height: 52px;
  overflow: hidden;
  border-radius: 10px;
  background: #f3eee5;
}

.category-placeholder {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  color: #b3ada1;
  font-size: 12px;
}
</style>
