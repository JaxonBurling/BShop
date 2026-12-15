import { defineStore } from 'pinia'

const STORAGE_KEY = 'qc_mall_user'

const readStoredAuth = () => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return { token: '', user: null }
    const data = JSON.parse(raw)
    return {
      token: typeof data.token === 'string' ? data.token : '',
      user: data.user || null,
    }
  } catch (error) {
    return { token: '', user: null }
  }
}

export const useUserStore = defineStore('user', {
  state: () => readStoredAuth(),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    displayName: (state) => state.user?.nickname || state.user?.username || '会员',
    avatar: (state) => state.user?.avatar || '',
  },
  actions: {
    persist() {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ token: this.token, user: this.user })
      )
    },
    setAuth(payload) {
      this.token = payload.token
      this.user = payload.user
      this.persist()
    },
    setUser(user) {
      this.user = user
      this.persist()
    },
    logout() {
      this.token = ''
      this.user = null
      this.persist()
    },
  },
})
