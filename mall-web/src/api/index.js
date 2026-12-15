import request from '../utils/request'
import config from '../config'

export function uploadURL() {
  return config.baseURL + '/upload'
}

export function register(data) {
  return request.post('/auth/register', data)
}

export function login(data) {
  return request.post('/auth/login', data)
}

export function getMe() {
  return request.get('/me')
}

export function updateMe(data) {
  return request.put('/me', data)
}

export function changePassword(data) {
  return request.post('/me/password', data)
}

export function getHome() {
  return request.get('/home')
}

export function getCategories() {
  return request.get('/categories')
}

export function getProducts(params) {
  return request.get('/products', { params })
}

export function getProduct(id) {
  return request.get(`/products/${id}`)
}

export function getCart() {
  return request.get('/cart')
}

export function addCartItem(data) {
  return request.post('/cart', data)
}

export function updateCartItem(id, data) {
  return request.put(`/cart/${id}`, data)
}

export function removeCartItem(id) {
  return request.delete(`/cart/${id}`)
}

export function clearCart() {
  return request.delete('/cart')
}

export function createOrder(data) {
  return request.post('/orders', data)
}

export function getOrders(params) {
  return request.get('/orders', { params })
}

export function getOrderSummary() {
  return request.get('/orders/summary')
}

export function getOrder(id) {
  return request.get(`/orders/${id}`)
}

export function payOrder(id) {
  return request.post(`/orders/${id}/pay`)
}

export function cancelOrder(id) {
  return request.post(`/orders/${id}/cancel`)
}

export function confirmOrder(id) {
  return request.post(`/orders/${id}/confirm`)
}
