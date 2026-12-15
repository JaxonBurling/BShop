import config from '../config'

const placeholder = '/images/placeholder.svg'

export function resolveImage(path) {
  if (!path) return placeholder
  if (/^https?:\/\//i.test(path)) return path
  return config.fileURL + path
}

export function handleImageError(event) {
  if (event?.target && !event.target.src.includes('/images/placeholder.svg')) {
    event.target.src = placeholder
  }
}

export function formatPrice(value) {
  const number = Number(value)
  return Number.isFinite(number) ? number.toFixed(2) : '0.00'
}

export function formatDateTime(value) {
  return value || '—'
}

export const ORDER_STATUS_META = {
  pending_payment: { text: '待支付', type: 'warning' },
  pending_shipping: { text: '待发货', type: 'primary' },
  pending_receipt: { text: '待收货', type: 'success' },
  completed: { text: '已完成', type: 'info' },
  cancelled: { text: '已取消', type: 'info' },
}

export function orderStatusText(status) {
  return ORDER_STATUS_META[status]?.text || status
}

export function orderStatusType(status) {
  return ORDER_STATUS_META[status]?.type || 'info'
}
