import { defineStore } from 'pinia'

const STORAGE_KEY = 'qc_admin_auth'

const emptyAdmin = () => ({
  id: null,
  username: '',
  avatar: '',
  last_login_at: '',
  last_login_ip: '',
})

const readStoredAuth = () => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return { token: '', admin: emptyAdmin() }
    const data = JSON.parse(raw)
    return {
      token: typeof data.token === 'string' ? data.token : '',
      admin: { ...emptyAdmin(), ...(data.admin || {}) },
    }
  } catch (error) {
    return { token: '', admin: emptyAdmin() }
  }
}

export const useAdminStore = defineStore('admin', {
  state: () => readStoredAuth(),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    displayName: (state) => state.admin?.username || '管理员',
    avatar: (state) => state.admin?.avatar || '',
  },
  actions: {
    persist() {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ token: this.token, admin: this.admin })
      )
    },
    setAuth(payload) {
      this.token = payload.token
      this.admin = { ...emptyAdmin(), ...(payload.admin || {}) }
      this.persist()
    },
    setAdmin(admin) {
      this.admin = { ...emptyAdmin(), ...(admin || {}) }
      this.persist()
    },
    logout() {
      this.token = ''
      this.admin = emptyAdmin()
      this.persist()
    },
  },
})
