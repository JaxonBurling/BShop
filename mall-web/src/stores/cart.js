import { defineStore } from 'pinia'
import {
  addCartItem,
  clearCart as clearCartApi,
  getCart,
  removeCartItem,
  updateCartItem,
} from '../api'

const emptySummary = () => ({
  total_quantity: 0,
  total_amount: 0,
  checkout_ready: false,
  item_count: 0,
})

export const useCartStore = defineStore('cart', {
  state: () => ({
    items: [],
    summary: emptySummary(),
    loading: false,
    loaded: false,
  }),
  getters: {
    badgeCount: (state) => state.summary.total_quantity || 0,
    isEmpty: (state) => state.items.length === 0,
  },
  actions: {
    applyPayload(payload) {
      this.items = payload?.items || []
      this.summary = payload?.summary || emptySummary()
      this.loaded = true
    },
    reset() {
      this.items = []
      this.summary = emptySummary()
      this.loaded = false
    },
    async fetchCart() {
      this.loading = true
      try {
        const data = await getCart()
        this.applyPayload(data)
        return data
      } finally {
        this.loading = false
      }
    },
    async addItem(productId, quantity = 1) {
      await addCartItem({ product_id: productId, quantity })
      await this.fetchCart()
    },
    async updateQuantity(itemId, quantity) {
      await updateCartItem(itemId, { quantity })
      await this.fetchCart()
    },
    async removeItem(itemId) {
      await removeCartItem(itemId)
      await this.fetchCart()
    },
    async clear() {
      await clearCartApi()
      this.reset()
      this.loaded = true
    },
  },
})
