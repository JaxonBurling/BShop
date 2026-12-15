import axios from 'axios'
import { ElMessage } from 'element-plus'
import config from '../config'
import router from '../router'
import { useAdminStore } from '../stores/admin'

const service = axios.create({
  baseURL: config.baseURL,
  timeout: 15000,
})

service.interceptors.request.use((request) => {
  const adminStore = useAdminStore()
  if (adminStore.token) {
    request.headers.Authorization = `Bearer ${adminStore.token}`
  }
  return request
})

service.interceptors.response.use(
  (response) => {
    const { errno, errmsg, data } = response.data || {}
    if (errno === 0) {
      if (errmsg) ElMessage.success(errmsg)
      return data ?? true
    }

    if (errno === 2) {
      useAdminStore().logout()
      const current = router.currentRoute.value
      if (current.name !== 'login') {
        router.push({ name: 'login', query: { redirect: current.fullPath } })
      }
    }
    ElMessage.error(errmsg || '请求失败')
    return Promise.reject(new Error(errmsg || '请求失败'))
  },
  (error) => {
    const message =
      error.response?.data?.errmsg ||
      (error.code === 'ECONNABORTED'
        ? '请求超时，请稍后重试'
        : '网络异常，请确认后端服务已启动')
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default service
