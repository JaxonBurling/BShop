<template>
  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <BrandLogo light />
          <p>
            晴川优品是一个面向日常生活的选物店。我们相信，好的东西不必喧哗，
            恰到好处的设计、踏实的材质和长久的陪伴，就是理想生活的样子。
          </p>
          <div class="footer-tags">
            <span>全场包邮</span>
            <span>7天无理由退换</span>
            <span>模拟支付演示</span>
          </div>
        </div>

        <div class="footer-col">
          <h4>逛逛商城</h4>
          <router-link to="/">首页</router-link>
          <router-link :to="{ name: 'products' }">全部商品</router-link>
          <router-link :to="{ name: 'cart' }">购物车</router-link>
          <router-link :to="{ name: 'orders' }">我的订单</router-link>
        </div>

        <div class="footer-col">
          <h4>会员服务</h4>
          <router-link :to="{ name: 'account' }">个人中心</router-link>
          <router-link :to="{ name: 'login' }">会员登录</router-link>
          <router-link :to="{ name: 'register' }">注册会员</router-link>
          <span class="footer-static">订单状态实时可查</span>
        </div>

        <div class="footer-col">
          <h4>购物说明</h4>
          <span class="footer-static">配送方式：快递免邮</span>
          <span class="footer-static">支付方式：模拟支付</span>
          <span class="footer-static">售后政策：7天无理由</span>
          <span class="footer-static">客服时间：9:00 - 21:00</span>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© {{ year }} 晴川优品 · 电商系统课程设计作品</span>
        <span>本站为课程设计演示项目，商品图片来自 Unsplash，仅用于学习交流。</span>
      </div>
    </div>
  </footer>
</template>

<script setup>
import BrandLogo from './BrandLogo.vue'

const year = new Date().getFullYear()
</script>

<style scoped>
.site-footer {
  margin-top: 20px;
  background: #143a30;
  color: rgba(246, 242, 233, 0.72);
}

.footer-top {
  display: grid;
  grid-template-columns: minmax(240px, 1.6fr) repeat(3, minmax(120px, 0.7fr));
  gap: 52px;
  padding: 56px 0 42px;
}

.footer-brand p {
  max-width: 380px;
  margin: 20px 0 22px;
  color: rgba(246, 242, 233, 0.6);
  font-size: 13px;
  line-height: 1.9;
}

.footer-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.footer-tags span {
  padding: 5px 12px;
  border: 1px solid rgba(246, 242, 233, 0.16);
  border-radius: 999px;
  color: rgba(246, 242, 233, 0.72);
  font-size: 12px;
}

.footer-col {
  display: flex;
  flex-direction: column;
  gap: 13px;
  font-size: 13px;
}

.footer-col h4 {
  margin: 4px 0 8px;
  color: #f6f2e9;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.08em;
}

.footer-col a {
  width: fit-content;
  color: rgba(246, 242, 233, 0.66);
  transition: color 0.2s ease;
}

.footer-col a:hover {
  color: #f6f2e9;
}

.footer-static {
  color: rgba(246, 242, 233, 0.5);
}

.footer-bottom {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 24px;
  padding: 20px 0 24px;
  border-top: 1px solid rgba(246, 242, 233, 0.1);
  color: rgba(246, 242, 233, 0.42);
  font-size: 12px;
}

@media (max-width: 960px) {
  .footer-top {
    grid-template-columns: 1fr 1fr;
    gap: 34px;
  }

  .footer-brand {
    grid-column: 1 / -1;
  }
}

@media (max-width: 560px) {
  .footer-top {
    grid-template-columns: 1fr;
    padding-top: 42px;
  }

  .footer-bottom {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
