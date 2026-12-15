<template>
  <div class="page-shell checkout-page">
    <div class="container">
      <header class="checkout-head">
        <div>
          <p class="eyebrow">CHECKOUT</p>
          <h1 class="page-title">确认订单</h1>
          <p class="page-desc">再核对一下收货信息，确认无误后就可以提交订单啦。</p>
        </div>
        <div class="checkout-steps">
          <span class="done"><el-icon><ShoppingBag /></el-icon>购物车</span>
          <i></i>
          <span class="current"><el-icon><EditPen /></el-icon>确认订单</span>
          <i></i>
          <span><el-icon><Wallet /></el-icon>完成支付</span>
        </div>
      </header>

      <div v-if="loading" class="checkout-loading surface" v-loading="true"></div>

      <div v-else-if="invalid" class="invalid-card surface">
        <EmptyPanel
          icon="Warning"
          title="暂时无法结算"
          :description="invalidMessage"
        >
          <el-button type="primary" round @click="router.push({ name: 'cart' })">
            返回购物车
          </el-button>
        </EmptyPanel>
      </div>

      <div v-else class="checkout-layout">
        <div class="checkout-main">
          <section class="form-card surface">
            <div class="card-heading">
              <div>
                <p class="eyebrow">DELIVERY</p>
                <h2>收货信息</h2>
              </div>
              <span class="required-note"><i>*</i> 为必填项</span>
            </div>

            <el-form
              ref="formRef"
              :model="form"
              :rules="rules"
              label-position="top"
              class="receiver-form"
              @submit.prevent
            >
              <div class="form-grid">
                <el-form-item label="收货人" prop="receiver_name">
                  <el-input
                    v-model.trim="form.receiver_name"
                    size="large"
                    maxlength="30"
                    placeholder="请填写收货人姓名"
                  >
                    <template #prefix><el-icon><User /></el-icon></template>
                  </el-input>
                </el-form-item>
                <el-form-item label="联系电话" prop="receiver_phone">
                  <el-input
                    v-model.trim="form.receiver_phone"
                    size="large"
                    maxlength="20"
                    placeholder="请填写手机号或联系电话"
                  >
                    <template #prefix><el-icon><Phone /></el-icon></template>
                  </el-input>
                </el-form-item>
              </div>

              <el-form-item label="收货地址" prop="receiver_address">
                <el-input
                  v-model.trim="form.receiver_address"
                  type="textarea"
                  :rows="3"
                  maxlength="255"
                  show-word-limit
                  resize="none"
                  placeholder="请填写省、市、区、街道、门牌号等完整地址"
                />
              </el-form-item>

              <el-form-item label="订单备注" prop="remark">
                <el-input
                  v-model.trim="form.remark"
                  type="textarea"
                  :rows="2"
                  maxlength="200"
                  show-word-limit
                  resize="none"
                  placeholder="选填，例如配送时间、包装要求等"
                />
              </el-form-item>
            </el-form>
          </section>

          <section class="method-card surface">
            <div class="method-item">
              <span class="method-icon"><el-icon><Van /></el-icon></span>
              <div>
                <strong>配送方式</strong>
                <p>快递配送 · 全场包邮</p>
              </div>
              <el-tag type="success" round effect="plain">免运费</el-tag>
            </div>
            <div class="method-item">
              <span class="method-icon"><el-icon><Wallet /></el-icon></span>
              <div>
                <strong>支付方式</strong>
                <p>模拟支付（课程设计演示，不会产生真实扣款）</p>
              </div>
              <el-tag type="warning" round effect="plain">模拟支付</el-tag>
            </div>
          </section>
        </div>

        <aside class="order-summary surface">
          <div class="summary-head">
            <h2>订单确认</h2>
            <span>{{ items.length }} 种商品</span>
          </div>

          <div class="summary-items">
            <div v-for="item in items" :key="item.product.id" class="summary-item">
              <span class="summary-image">
                <img
                  :src="resolveImage(item.product.picture)"
                  :alt="item.product.name"
                  @error="handleImageError"
                />
              </span>
              <div class="summary-item-info">
                <strong class="line-clamp-1">{{ item.product.name }}</strong>
                <small class="line-clamp-1">{{ item.product.spec }}</small>
                <span>¥{{ formatPrice(item.product.price) }} × {{ item.quantity }}</span>
              </div>
              <span class="summary-item-subtotal">¥{{ formatPrice(item.subtotal) }}</span>
            </div>
          </div>

          <div class="summary-lines">
            <div>
              <span>商品件数</span>
              <strong>{{ totalQuantity }} 件</strong>
            </div>
            <div>
              <span>商品合计</span>
              <strong>¥{{ formatPrice(totalAmount) }}</strong>
            </div>
            <div>
              <span>运费</span>
              <strong class="free">¥0.00</strong>
            </div>
          </div>

          <div class="summary-total">
            <span>应付总额</span>
            <span class="price">
              <span class="symbol">¥</span>{{ formatPrice(totalAmount) }}
            </span>
          </div>

          <el-button
            type="primary"
            size="large"
            round
            class="submit-btn"
            :loading="submitting"
            @click="submitOrder"
          >
            提交订单
            <el-icon v-if="!submitting" class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
          <p class="submit-note">提交后将进入订单详情页，可继续完成模拟支付。</p>
          <router-link class="back-link" :to="backTarget">
            <el-icon><ArrowLeft /></el-icon>{{ backLabel }}
          </router-link>
        </aside>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import EmptyPanel from '../components/EmptyPanel.vue'
import { createOrder, getProduct } from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import {
  formatPrice,
  handleImageError,
  resolveImage,
} from '../utils/format'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const loading = ref(true)
const invalid = ref(false)
const invalidMessage = ref('')
const submitting = ref(false)
const formRef = ref()
const directItem = ref(null)

const form = reactive({
  receiver_name: '',
  receiver_phone: '',
  receiver_address: '',
  remark: '',
})

const rules = {
  receiver_name: [
    { required: true, message: '请填写收货人姓名', trigger: 'blur' },
    { min: 1, max: 30, message: '收货人姓名不能超过30个字符', trigger: 'blur' },
  ],
  receiver_phone: [
    { required: true, message: '请填写联系电话', trigger: 'blur' },
    {
      pattern: /^[0-9+\- ]{6,20}$/,
      message: '联系电话格式不正确',
      trigger: 'blur',
    },
  ],
  receiver_address: [
    { required: true, message: '请填写收货地址', trigger: 'blur' },
    { min: 5, max: 255, message: '请填写完整的收货地址', trigger: 'blur' },
  ],
}

const buyNowId = computed(() => {
  const value = route.query.buy_now
  return value === undefined || value === null ? '' : String(value)
})
const buyNowMode = computed(() => buyNowId.value !== '')

const items = computed(() => {
  if (buyNowMode.value) {
    return directItem.value ? [directItem.value] : []
  }
  return cartStore.items
    .filter((item) => item.product)
    .map((item) => ({
      product: item.product,
      quantity: item.quantity,
      subtotal: item.subtotal,
    }))
})

const totalQuantity = computed(() =>
  items.value.reduce((sum, item) => sum + item.quantity, 0)
)

const totalAmount = computed(() =>
  items.value.reduce((sum, item) => sum + Number(item.subtotal || 0), 0)
)

const backTarget = computed(() =>
  buyNowMode.value && buyNowId.value
    ? { name: 'product', params: { id: buyNowId.value } }
    : { name: 'cart' }
)

const backLabel = computed(() => (buyNowMode.value ? '返回商品详情' : '返回购物车'))

const fillFromProfile = () => {
  if (!form.receiver_name) {
    form.receiver_name =
      userStore.user?.nickname || userStore.user?.username || ''
  }
  if (!form.receiver_phone) {
    form.receiver_phone = userStore.user?.phone || ''
  }
}

const loadCheckout = async () => {
  loading.value = true
  invalid.value = false
  invalidMessage.value = ''
  fillFromProfile()
  try {
    if (buyNowMode.value) {
      const quantity = Number.parseInt(route.query.qty, 10)
      if (!Number.isInteger(quantity) || quantity < 1) {
        invalid.value = true
        invalidMessage.value = '购买数量不正确，请返回商品详情重新选择。'
        return
      }
      const product = await getProduct(buyNowId.value)
      if (!product.on_sale) {
        invalid.value = true
        invalidMessage.value = '这件商品已下架，去看看其他好物吧。'
        return
      }
      if (product.stock < quantity) {
        invalid.value = true
        invalidMessage.value = `库存不足，当前仅剩 ${product.stock} 件。`
        return
      }
      directItem.value = {
        product,
        quantity,
        subtotal: Number(product.price) * quantity,
      }
    } else {
      const data = await cartStore.fetchCart()
      if (!data?.items?.length) {
        invalid.value = true
        invalidMessage.value = '购物车还是空的，先去挑选喜欢的好物吧。'
        return
      }
      if (!data.summary?.checkout_ready) {
        invalid.value = true
        invalidMessage.value = '购物车中存在已下架或库存不足的商品，请返回购物车处理后再结算。'
      }
    }
  } catch (error) {
    invalid.value = true
    invalidMessage.value = buyNowMode.value
      ? '商品信息加载失败，请返回商品详情重试。'
      : '购物车信息加载失败，请稍后重试。'
  } finally {
    loading.value = false
  }
}

const submitOrder = async () => {
  if (!formRef.value || submitting.value) return
  let valid = false
  try {
    valid = await formRef.value.validate()
  } catch (error) {
    return
  }
  if (!valid) return

  const payload = {
    receiver_name: form.receiver_name,
    receiver_phone: form.receiver_phone,
    receiver_address: form.receiver_address,
    remark: form.remark,
  }
  if (buyNowMode.value) {
    payload.buy_now = {
      product_id: Number(buyNowId.value),
      quantity: directItem.value.quantity,
    }
  }

  submitting.value = true
  try {
    const order = await createOrder(payload)
    if (!buyNowMode.value) {
      await cartStore.fetchCart().catch(() => {})
    }
    router.replace({
      name: 'orderDetail',
      params: { id: order.id },
      query: { pay: '1' },
    })
  } catch (error) {
    // The request interceptor already shows the error message.
  } finally {
    submitting.value = false
  }
}

onMounted(loadCheckout)
</script>

<style scoped>
.checkout-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  margin-bottom: 28px;
}

.checkout-steps {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 10px;
  color: #a29d93;
  font-size: 12px;
}

.checkout-steps span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
}

.checkout-steps .done {
  color: #7d9184;
}

.checkout-steps .current {
  color: var(--brand);
  font-weight: 600;
}

.checkout-steps i {
  display: inline-block;
  width: 22px;
  height: 1px;
  background: #d9d2c6;
}

.checkout-loading {
  min-height: 420px;
}

.invalid-card {
  overflow: hidden;
}

.checkout-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 370px;
  gap: 26px;
  align-items: start;
}

.checkout-main {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-card {
  padding: 28px 30px 12px;
}

.card-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 22px;
}

.card-heading .eyebrow {
  margin-bottom: 6px;
}

.card-heading h2 {
  margin: 0;
  font-size: 20px;
  letter-spacing: -0.01em;
}

.required-note {
  color: #a09b91;
  font-size: 11px;
}

.required-note i {
  color: #c97550;
  font-style: normal;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 20px;
}

.receiver-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  font-size: 12px;
}

.receiver-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.method-card {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.method-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 26px;
  border-bottom: 1px solid #f0ebe1;
}

.method-item:last-child {
  border-bottom: 0;
}

.method-icon {
  display: inline-flex;
  width: 42px;
  height: 42px;
  flex-shrink: 0;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 19px;
}

.method-item > div {
  min-width: 0;
  flex: 1;
}

.method-item strong {
  display: block;
  margin-bottom: 4px;
  font-size: 13px;
  font-weight: 600;
}

.method-item p {
  margin: 0;
  color: #8e948d;
  font-size: 12px;
  line-height: 1.5;
}

.order-summary {
  position: sticky;
  top: 22px;
  padding: 24px 22px 22px;
}

.summary-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.summary-head h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}

.summary-head span {
  color: #9d988e;
  font-size: 12px;
}

.summary-items {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-height: 300px;
  overflow-y: auto;
  padding-right: 2px;
}

.summary-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.summary-image {
  display: block;
  width: 54px;
  height: 54px;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 10px;
  background: #eee9df;
}

.summary-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.summary-item-info {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 3px;
}

.summary-item-info strong {
  color: #3d4942;
  font-size: 12px;
  font-weight: 600;
}

.summary-item-info small {
  color: #a29d92;
  font-size: 10px;
}

.summary-item-info span {
  color: #858d86;
  font-size: 11px;
}

.summary-item-subtotal {
  flex-shrink: 0;
  color: var(--brand-deep);
  font-family: 'DIN Alternate', 'Georgia', serif;
  font-size: 13px;
  font-weight: 700;
}

.summary-lines {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px dashed #e1dacf;
}

.summary-lines > div {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 10px;
  color: #8b918a;
  font-size: 12px;
}

.summary-lines strong {
  color: #48544c;
  font-weight: 500;
}

.summary-lines .free {
  color: var(--brand);
}

.summary-total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  margin: 16px 0 20px;
  padding-top: 16px;
  border-top: 1px solid #eee8dd;
  color: #4a564f;
  font-size: 13px;
}

.summary-total .price {
  font-size: 28px;
}

.submit-btn {
  width: 100%;
}

.submit-note {
  margin: 10px 0 14px;
  color: #a09b91;
  font-size: 11px;
  line-height: 1.6;
  text-align: center;
}

.back-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  width: 100%;
  color: #7e877f;
  font-size: 12px;
}

.back-link:hover {
  color: var(--brand);
}

@media (max-width: 1000px) {
  .checkout-layout {
    grid-template-columns: 1fr;
  }

  .order-summary {
    position: static;
    order: -1;
  }
}

@media (max-width: 780px) {
  .checkout-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
    margin-bottom: 20px;
  }

  .checkout-steps {
    width: 100%;
    overflow-x: auto;
  }

  .form-card {
    padding: 22px 18px 6px;
  }

  .form-grid {
    grid-template-columns: 1fr;
    gap: 0;
  }

  .method-item {
    padding: 16px 18px;
  }

  .method-item .el-tag {
    display: none;
  }
}
</style>
