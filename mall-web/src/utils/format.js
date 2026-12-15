import config from '../config'

const placeholder = '/images/placeholder.svg'

export function resolveImage(path) {
  if (!path) return placeholder
  if (/^https?:\/\//i.test(path)) return path
  return config.fileURL + path
}

export function formatPrice(value) {
  const number = Number(value)
  return Number.isFinite(number) ? number.toFixed(2) : '0.00'
}

export function formatDateTime(value) {
  if (!value) return '—'
  return value
}

export function money(value) {
  return `¥${formatPrice(value)}`
}

export function handleImageError(event) {
  if (event?.target && !event.target.src.includes('/images/placeholder.svg')) {
    event.target.src = placeholder
  }
}

export const ORDER_STATUS_META = {
  pending_payment: {
    text: '待支付',
    type: 'warning',
    hint: '订单已提交，请尽快完成支付',
    step: 1,
  },
  pending_shipping: {
    text: '待发货',
    type: 'primary',
    hint: '支付成功，商家正在为你备货',
    step: 2,
  },
  pending_receipt: {
    text: '待收货',
    type: 'success',
    hint: '包裹已发出，请留意物流信息',
    step: 3,
  },
  completed: {
    text: '已完成',
    type: 'info',
    hint: '订单已完成，感谢你的选择',
    step: 4,
  },
  cancelled: {
    text: '已取消',
    type: 'info',
    hint: '订单已取消，库存已返还',
    step: 0,
  },
}

export function orderStatusText(status) {
  return ORDER_STATUS_META[status]?.text || status
}

export function orderStatusType(status) {
  return ORDER_STATUS_META[status]?.type || 'info'
}
