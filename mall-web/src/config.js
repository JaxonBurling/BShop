export default {
  // Dev uses Vite proxy (/api -> Flask). For a built deployment, set VITE_API_BASE.
  baseURL: import.meta.env.VITE_API_BASE || '/api',
  // In dev, uploaded images are proxied through /uploads. For separate deployments,
  // set VITE_FILE_BASE (for example http://127.0.0.1:5000).
  fileURL: import.meta.env.VITE_FILE_BASE || '',
  siteName: '晴川优品',
}
