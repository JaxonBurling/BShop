import request from '../utils/request'
import config from '../config'

export function uploadPictureURL() {
  return config.baseURL + '/admin/upload/picture'
}

// Authentication & profile
export function login(data) {
  return request.post('/admin/login', data)
}

export function getAdmin() {
  return request.get('/admin/admin')
}

export function changeAdminPassword(data) {
  return request.post('/admin/admin/changePassword', data)
}

export function changeAdminAvatar(data) {
  return request.post('/admin/admin/changeAvatar', data)
}

// Dashboard
export function getDashboard() {
  return request.get('/admin/dashboard')
}

// Categories
export function getCategoryList() {
  return request.get('/admin/category/list')
}

export function getCategory(params) {
  return request.get('/admin/category', { params })
}

export function addCategory(data) {
  return request.post('/admin/category/add', data)
}

export function editCategory(data) {
  return request.post('/admin/category/save', data)
}

export function delCategory(data) {
  return request.post('/admin/category/del', data)
}

// Goods
export function getGoodsList(params) {
  return request.get('/admin/goods/list', { params })
}

export function getGoods(params) {
  return request.get('/admin/goods', { params })
}

export function addGoods(data) {
  return request.post('/admin/goods/add', data)
}

export function editGoods(data) {
  return request.post('/admin/goods/save', data)
}

export function delGoods(data) {
  return request.post('/admin/goods/del', data)
}

export function changeGoodsStatus(data) {
  return request.post('/admin/goods/status', data)
}

// Orders
export function getOrderList(params) {
  return request.get('/admin/order/list', { params })
}

export function getOrder(params) {
  return request.get('/admin/order', { params })
}

export function shipOrder(data) {
  return request.post('/admin/order/ship', data)
}

export function cancelOrder(data) {
  return request.post('/admin/order/cancel', data)
}

// Members
export function getUserList(params) {
  return request.get('/admin/user/list', { params })
}

export function changeUserStatus(data) {
  return request.post('/admin/user/status', data)
}
