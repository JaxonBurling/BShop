<template>
  <div class="admin-page">
    <div class="page-top">
      <div>
        <h2>会员管理</h2>
        <p>查看注册会员、消费情况，并可启用或禁用会员账号。禁用后该会员将无法登录商城。</p>
      </div>
      <el-button size="large" :loading="loading" @click="loadUsers">
        <el-icon class="el-icon--left"><Refresh /></el-icon>刷新会员
      </el-button>
    </div>

    <div class="panel table-panel">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input
            v-model.trim="keyword"
            class="keyword-input"
            placeholder="搜索用户名 / 昵称 / 手机号"
            clearable
            @keyup.enter="applySearch"
            @clear="applySearch"
          >
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-button @click="applySearch">
            <el-icon class="el-icon--left"><Search /></el-icon>查询
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
        </div>
        <div class="toolbar-right">
          <span class="member-count">共 {{ total }} 位会员</span>
        </div>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="users" empty-text="暂无符合条件的会员">
          <el-table-column prop="id" label="编号" width="80">
            <template #default="{ row }">
              <span class="id-text">#{{ row.id }}</span>
            </template>
          </el-table-column>
          <el-table-column label="会员" min-width="220">
            <template #default="{ row }">
              <div class="member-cell">
                <span class="member-avatar">
                  <img
                    v-if="row.avatar"
                    :src="resolveImage(row.avatar)"
                    :alt="row.nickname"
                    @error="handleImageError"
                  />
                  <span v-else>{{ (row.nickname || row.username || '会').slice(0, 1) }}</span>
                </span>
                <div>
                  <strong>{{ row.nickname || row.username }}</strong>
                  <small>@{{ row.username }}</small>
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="手机号" width="140">
            <template #default="{ row }">
              <span class="phone-text">{{ row.phone || '未填写' }}</span>
            </template>
          </el-table-column>
          <el-table-column label="订单数" width="90">
            <template #default="{ row }">
              <span class="number-text">{{ row.order_count }}</span>
            </template>
          </el-table-column>
          <el-table-column label="累计消费" width="120">
            <template #default="{ row }">
              <span class="price-text">¥{{ formatPrice(row.total_spent) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="130">
            <template #default="{ row }">
              <div class="status-cell">
                <el-switch
                  :model-value="row.status === 1"
                  :loading="row._statusLoading"
                  @change="(value) => changeStatus(row, value)"
                />
                <span :class="{ disabled: row.status !== 1 }">
                  {{ row.status === 1 ? '正常' : '已禁用' }}
                </span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="注册时间" width="160">
            <template #default="{ row }">
              <span class="time-text">{{ formatDateTime(row.created_at).slice(0, 16) }}</span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="pager-row">
        <span class="total-text">共 {{ total }} 位会员</span>
        <el-pagination
          v-model:current-page="page"
          background
          layout="prev, pager, next"
          :total="total"
          :page-size="pagesize"
          @current-change="loadUsers"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessageBox } from 'element-plus'
import { changeUserStatus, getUserList } from '../api'
import {
  formatDateTime,
  formatPrice,
  handleImageError,
  resolveImage,
} from '../utils/format'

const users = ref([])
const total = ref(0)
const page = ref(1)
const pagesize = 8
const loading = ref(false)
const keyword = ref('')

const loadUsers = async () => {
  loading.value = true
  try {
    const params = { page: page.value, pagesize }
    if (keyword.value) params.keyword = keyword.value
    const data = await getUserList(params)
    users.value = (data.list || []).map((item) => ({ ...item, _statusLoading: false }))
    total.value = data.total || 0
  } catch (error) {
    users.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const applySearch = () => {
  page.value = 1
  loadUsers()
}

const resetSearch = () => {
  keyword.value = ''
  page.value = 1
  loadUsers()
}

const changeStatus = async (row, value) => {
  if (row._statusLoading) return
  const nextStatus = value ? 1 : 0
  if (nextStatus === 0) {
    try {
      await ElMessageBox.confirm(
        `确定要禁用会员「${row.nickname || row.username}」吗？禁用后该会员将无法登录商城。`,
        '禁用会员',
        {
          confirmButtonText: '确认禁用',
          cancelButtonText: '取消',
          type: 'warning',
        }
      )
    } catch (error) {
      return
    }
  }
  row._statusLoading = true
  try {
    const updated = await changeUserStatus({ id: row.id, status: nextStatus })
    row.status = updated.status
  } catch (error) {
    // Keep the original status on failure.
  } finally {
    row._statusLoading = false
  }
}

onMounted(loadUsers)
</script>

<style scoped>
.member-count {
  color: #969184;
  font-size: 12px;
}

.id-text {
  color: #99958b;
  font-family: 'SFMono-Regular', Consolas, monospace;
  font-size: 11px;
}

.member-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.member-avatar {
  display: inline-flex;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 13px;
  font-weight: 700;
}

.member-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.member-cell div {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.member-cell strong {
  color: #3a463f;
  font-size: 13px;
  font-weight: 600;
}

.member-cell small {
  color: #a29d92;
  font-size: 11px;
}

.phone-text {
  color: #69746d;
  font-size: 12px;
}

.number-text {
  color: #4f5c54;
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 14px;
}

.price-text {
  font-size: 14px;
}

.status-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-cell span {
  color: #6f7a73;
  font-size: 12px;
}

.status-cell span.disabled {
  color: #b47a55;
}

.time-text {
  color: #8c938c;
  font-size: 12px;
}
</style>
