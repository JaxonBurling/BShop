# 晴川优品电商系统

> 期末课程设计作品 · Vue 3 前台商城 + Vue 3 管理后台 + Flask REST API + MySQL 8

- 顾客商城：<http://127.0.0.1:5173>
- 管理后台：<http://127.0.0.1:5174>
- 后端接口：<http://127.0.0.1:5000/api/health>

![顾客商城首页](docs/screenshots/storefront-home.png)

---

## 1. 项目简介

“晴川优品”是一个面向生活好物的电商系统，围绕“浏览商品 → 加入购物车 / 立即购买 → 提交订单 → 模拟支付 → 后台发货 → 确认收货”的完整链路设计。项目参考了所提供的两份 Vue 3 脚手架的结构与知识点，补全为前后台分离、真实数据库联调、可直接运行和演示的期末作业版本。

系统包含三个可独立启动的应用：

| 应用 | 目录 | 端口 | 说明 |
| --- | --- | --- | --- |
| 顾客商城 | `mall-web/` | 5173 | 面向顾客的商城前台 |
| 管理后台 | `mall-admin/` | 5174 | 面向运营人员的后台 |
| Flask API | `backend/` | 5000 | 统一提供 JSON 接口、静态图片访问 |

数据库为 MySQL 8.x，数据库名 `qingchuan_mall`，共 7 张业务表，演示数据包含 1 个管理员、2 个会员、5 个一级分类、12 个二级分类、18 件商品与 9 笔订单。

### 核心特点

- 真实 MySQL 数据库与真实统计图表，不使用前端写死数据。
- 顾客端与后台均有完整的 JWT 登录、路由守卫与 Axios 请求拦截。
- 下单时预占库存、支付后累计销量、取消待支付订单自动回补库存，使用数据库事务与行锁保证一致性。
- 两级分类、商品相册、图片上传、会员启用 / 禁用、订单发货等后台功能完整。
- 前台为响应式页面，已检查桌面端与 390px 宽移动端布局。

---

## 2. 技术栈

| 层次 | 技术 |
| --- | --- |
| 前台商城 | Vue 3.5、Vite 7、Vue Router 4、Pinia 3、Element Plus 2.14、Axios 1.12 |
| 管理后台 | Vue 3.5、Vite 7、Vue Router 4、Pinia 3、Element Plus 2.14、Axios 1.12、ECharts 5.6 |
| 后端 | Python 3.12、Flask 3.1、Flask-SQLAlchemy 3.1、Flask-Cors 5、PyMySQL 1.1、PyJWT 2.10 |
| 数据库 | MySQL 8.1（InnoDB、utf8mb4、外键、行级锁） |
| 测试 | pytest 8.3（接口集成测试）+ Chrome DevTools 协议浏览器走查 |

前端版本在 `package.json` 中已锁定为精确版本，后端版本见 `backend/requirements.txt`。

---

## 3. 功能清单

### 3.1 顾客商城

| 模块 | 功能 |
| --- | --- |
| 首页 | 品牌主视觉、分类入口、本周精选、新品上架、服务承诺 |
| 分类与搜索 | 全部商品、一级 / 二级分类筛选、关键词搜索、销量 / 价格 / 最新排序、分页 |
| 商品详情 | 主图与相册切换、价格与划线价、规格、库存与销量、数量选择、同类推荐、购买须知 |
| 会员 | 注册、登录、退出、资料修改、头像上传、修改密码（修改后需重新登录） |
| 购物车 | 加入购物车、修改数量、移除、清空、库存与下架校验、金额小计 |
| 订单 | 购物车结算与“立即购买”、收货信息填写、模拟支付、取消待支付订单、确认收货、订单列表状态筛选、订单详情与进度条 |
| 响应式 | 首页、商品列表、详情、登录注册、个人中心等页面适配窄屏 |

### 3.2 管理后台

| 模块 | 功能 |
| --- | --- |
| 登录与鉴权 | 管理员登录、JWT 鉴权、角色隔离、最近登录时间与 IP 记录 |
| 数据概览 | 销售额、订单数、商品数、会员数、分类数、待发货数；近 12 个月销售额折线图与订单数柱状图；最近 6 笔订单 |
| 分类管理 | 两级分类树表格、新增、编辑、删除、图片上传、层级与占用校验 |
| 商品管理 | 搜索、分类 / 状态筛选、分页、新增、编辑、删除、上下架开关、主图与最多 6 张相册图片上传、库存预警 |
| 订单管理 | 订单搜索、状态筛选、分页、订单详情、发货、取消待支付订单 |
| 会员管理 | 会员搜索、分页、订单数、累计消费、启用 / 禁用账号（禁用后旧令牌立即失效） |
| 个人中心 | 管理员头像上传、修改密码（修改后需重新登录）、最近登录信息 |

---

## 4. 系统架构与目录

![系统总体架构图](docs/diagrams/architecture.png)

### 4.1 请求链路

1. 浏览器访问 Vite 开发服务器（5173 / 5174）。
2. 前端用 Axios 请求 `/api/**`；开发环境由 Vite 代理到 `http://127.0.0.1:5000`。
3. Flask 路由完成参数校验、JWT 鉴权、业务处理，通过 SQLAlchemy ORM 访问 MySQL。
4. 图片上传保存到 `backend/uploads/`，通过 `/uploads/**` 静态访问。
5. 所有接口返回统一结构：

```json
{ "errno": 0, "errmsg": "可选提示", "data": {} }
```

`errno` 约定：`0` 成功；`1` 业务错误；`2` 未登录 / 登录失效 / 登录身份不匹配；`4` 资源不存在。已处理的业务错误仍返回 HTTP 200，前端拦截器根据 `errno` 统一提示并处理登录失效。

### 4.2 目录结构

```text
qingchuan-mall/
├─ README.md
├─ backend/
│  ├─ app/
│  │  ├─ __init__.py          # Flask 应用工厂、错误处理、上传静态目录
│  │  ├─ config.py            # 读取 .env，构造 MySQL 连接
│  │  ├─ extensions.py        # db、cors
│  │  ├─ models.py            # 7 张业务表的 ORM 模型
│  │  ├─ serializers.py       # 统一序列化输出
│  │  ├─ auth_helpers.py      # JWT 签发与角色鉴权装饰器
│  │  ├─ utils.py             # 响应、校验、上传等工具
│  │  ├─ services.py          # 下单 / 支付 / 取消 / 发货 / 收货事务
│  │  └─ routes/              # public、auth、cart、orders、admin_*
│  ├─ tests/test_api.py       # pytest 接口集成测试
│  ├─ uploads/                # 演示图片与运行时上传文件
│  ├─ requirements.txt
│  ├─ run.py
│  ├─ .env.example
│  └─ .env                    # 本地数据库配置（不提交到公开仓库）
├─ database/
│  └─ init.sql                # 演示机一键初始化脚本（建库、建表、演示数据）
├─ mall-web/                  # 顾客商城 Vue 项目
│  ├─ src/
│  │  ├─ api/ · stores/ · utils/ · router/
│  │  ├─ components/          # SiteHeader、BrandLogo、ProductCard 等
│  │  ├─ layouts/ShopLayout.vue
│  │  └─ pages/               # Home、ProductList、ProductDetail、Cart、Checkout、Orders、OrderDetail、Account、Auth、NotFound
│  ├─ public/images/          # 首页主视觉、占位图
│  ├─ package.json · vite.config.js
│  └─ .env.example
├─ mall-admin/                # 管理后台 Vue 项目
│  ├─ src/
│  │  ├─ components/          # SideMenu、AdminHeader、ImageUploader、CategoryEdit、GoodsEdit、BrandLogo
│  │  ├─ layouts/AdminLayout.vue
│  │  ├─ pages/               # Login、Dashboard、Category、Goods、Orders、Users、Settings
│  │  └─ api/ · stores/ · utils/ · router/
│  ├─ public/images/
│  ├─ package.json · vite.config.js
│  └─ .env.example
├─ docs/
│  ├─ 晴川优品电商系统课程设计报告.docx
│  ├─ diagrams/               # 架构图、ER 图、订单状态图（SVG + PNG）
│  ├─ screenshots/            # 系统运行截图
│  └─ tools/                  # 报告与图表生成脚本
└─ scripts/
   ├─ init-db.ps1             # 读取 backend/.env 并导入 database/init.sql
   └─ start-all.ps1           # 一键启动三个服务（Windows PowerShell）
```

---

## 5. 数据库设计

![数据库 ER 图](docs/diagrams/er-diagram.png)

### 5.1 数据表

| 表 | 作用 | 关键字段 / 约束 |
| --- | --- | --- |
| `admins` | 管理员账号 | `username` 唯一；密码使用 scrypt 哈希；记录 `last_login_at`、`last_login_ip` |
| `users` | 会员账号 | `username` 唯一；`status` 1 正常 / 0 禁用 |
| `categories` | 两级分类 | `pid = 0` 为一级分类；只允许两级；分类下有子分类或商品时不可删除 |
| `products` | 商品 | 外键 `category_id`；`price`、`original_price` 为 DECIMAL；`album` 为 JSON；商品只能挂在二级分类 |
| `cart_items` | 购物车项 | 唯一约束 `(user_id, product_id)`；商品或会员删除时级联清理 |
| `orders` | 订单 | `order_no` 唯一；保存收货信息与状态、各阶段时间；外键 `user_id` |
| `order_items` | 订单明细快照 | 保存商品名、图片、规格、单价、数量、小计；商品删除后 `product_id` 置空，历史订单仍可查看 |

补充说明：

- 金额使用 `DECIMAL(10,2)`，避免浮点误差；接口输出为数值供前端格式化。
- 订单状态：`pending_payment`（待支付）、`pending_shipping`（待发货）、`pending_receipt`（待收货）、`completed`（已完成）、`cancelled`（已取消）。
- 提交订单时锁定并扣减库存；支付后累计销量；只有待支付订单可以取消，取消时返还库存。
- 数据库初始化脚本会创建 `qingchuan_mall` 库、所有表、索引、外键和演示数据，并动态生成“相对当前时间”的演示订单，保证任意日期导入后，近 12 个月图表都有数据。

### 5.2 订单状态流转

![订单状态流转](docs/diagrams/order-state.png)

### 5.3 演示数据规模

| 数据 | 数量 |
| --- | --- |
| 管理员 | 1 |
| 会员 | 2 |
| 分类 | 17（5 个一级 + 12 个二级） |
| 商品 | 18 |
| 订单 | 9（覆盖全部 5 种状态） |
| 订单明细 | 18 |

---

## 6. 快速开始

### 6.1 环境要求

| 软件 | 版本 |
| --- | --- |
| Node.js | ≥ 20.19.0（本项目在 Node 24.20.0 验证） |
| npm | 建议 npm 10+ |
| Python | 3.10+（本项目在 Python 3.12.14 验证） |
| MySQL | 8.x（本项目在 MySQL 8.1.0 验证） |
| 浏览器 | Chrome / Edge 新版本 |

> 项目默认在 Windows 下用 PowerShell 演示。Linux / macOS 的命令只需把 `.venv\Scripts\python.exe` 换成 `.venv/bin/python`。

### 6.2 初始化数据库（演示机）

先准备 `backend/.env`：

```powershell
cd backend
Copy-Item .env.example .env
# 编辑 .env，填写 DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME
```

然后导入初始化脚本。**该脚本会重建 `qingchuan_mall` 中的业务表，请勿直接对含有重要数据的库执行。**

方式一（推荐，使用初始化脚本）：

```powershell
# 在项目根目录执行
powershell -ExecutionPolicy Bypass -File .\scripts\init-db.ps1
# 确认无误后会自动读取 backend\.env 并导入 database\init.sql
```

也可以直接双击 `scripts\init-db.bat`。

方式二（手动执行 MySQL 命令）：

```powershell
# Windows PowerShell
Get-Content -Raw .\database\init.sql | mysql -u root -p --default-character-set=utf8mb4

# 或者使用 source（路径按实际修改）
mysql -u root -p --default-character-set=utf8mb4 -e "source database/init.sql"
```

```bash
# cmd / Git Bash / Linux / macOS
mysql -u root -p --default-character-set=utf8mb4 < database/init.sql
```

也可以把 `database/init.sql` 直接导入 Navicat / MySQL Workbench 执行。

### 6.3 安装并启动后端

```powershell
cd backend
py -3 -m venv .venv                       # 或 python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

后端默认监听 `http://127.0.0.1:5000`。访问 <http://127.0.0.1:5000/api/health> 返回 `errno: 0` 表示启动成功。

### 6.4 安装并启动前端

```powershell
# 顾客商城
cd mall-web
npm install
npm run dev

# 管理后台（另开一个终端）
cd mall-admin
npm install
npm run dev
```

打开：

- 顾客商城：<http://127.0.0.1:5173>
- 管理后台：<http://127.0.0.1:5174>

### 6.5 一键启动（Windows）

后端虚拟环境与前端 `node_modules` 准备好之后，可在项目根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-all.ps1
```

脚本会打开三个独立 PowerShell 窗口分别运行 Flask、顾客商城和管理后台；关闭某个窗口即可停止对应服务。若 5000 / 5173 / 5174 已有服务在运行，脚本会跳过对应项。也可以直接双击 `scripts\start-all.bat`。

> 初始化数据包含可用于登录的后台管理员账号和会员账号，登录凭据不写入仓库，由项目维护者单独提供。密码使用 scrypt 哈希存储，不会明文落库；首次登录后建议在个人中心修改密码。

### 6.6 可选环境变量

后端配置在 `backend/.env`，常用项：

```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的MySQL密码
DB_NAME=qingchuan_mall
JWT_EXPIRE_DAYS=7
BACKEND_PORT=5000
CORS_ORIGINS=*
```

前端默认使用 Vite 代理，无需额外配置。若同时部署前后端构建产物，可在对应前端项目创建 `.env.production` 或 `.env.local`：

```ini
VITE_API_BASE=http://127.0.0.1:5000/api
VITE_FILE_BASE=http://127.0.0.1:5000
VITE_STORE_URL=http://127.0.0.1:5173
```

---

## 7. 关键实现说明

### 7.1 鉴权与登录态

- 管理员与会员各自使用独立的 JWT，载荷包含 `sub`（用户 ID）和 `role`（`user` / `admin`），有效期 7 天。
- 后端装饰器 `auth_required(role)` 同时校验令牌签名、过期时间、角色和账号状态；会员被禁用后旧令牌立即失效。
- 前端使用 Pinia 保存令牌与用户信息，并持久化到 `localStorage`（顾客端键 `qc_mall_user`，后台键 `qc_admin_auth`）。
- Axios 请求拦截器自动添加 `Authorization: Bearer <token>`；响应拦截器统一处理 `errno`，遇到 `errno = 2` 会清理登录态并跳转登录页。
- 后端同时兼容参考项目中 `jwt` 自定义请求头的读取方式。

### 7.2 订单与库存一致性

下单事务位于 `backend/app/services.py`：

1. 使用 `SELECT ... FOR UPDATE` 锁定当前会员的购物车项与对应商品行。
2. 校验商品是否上架、库存是否充足，计算总价（后端计算，不信任前端金额）。
3. 写入订单与订单明细快照，扣减库存，清空购物车，提交事务。
4. 任意一步失败则回滚。

“立即购买”走单独的直接下单函数，不经过也不清空购物车。支付成功后累计销量，取消待支付订单时交还库存；会员端与后台端共用同一套状态校验。订单状态图见 5.2 节。

### 7.3 两级分类与商品归属

- 商品只能选择二级分类；后台新增 / 编辑商品时用分组下拉框过滤，后端也会二次校验。
- 分类编辑不允许调整分类级别，避免一级 / 二级关系混乱。
- 删除分类前检查子分类与商品数量；删除商品时，购物车项级联删除，订单明细中的 `product_id` 置空但保留商品快照。

### 7.4 图片上传

- 上传接口：后台 `/api/admin/upload/picture`，会员头像 `/api/upload`。
- 仅允许 jpg、jpeg、png、gif、webp 格式，单文件不超过 5MB。
- 上传后使用随机 UUID 文件名保存到 `backend/uploads/<type>/`，返回 `/uploads/...` 访问路径。
- 商品主图、商品相册、分类图片、管理员头像、会员头像均可在界面中上传与预览。

> 当前只做了扩展名、类型和大小校验，未对图片内容做病毒 / 二次渲染检查，适合课程演示，不应直接用于生产环境。

### 7.5 仪表盘统计

- 统计接口：`GET /api/admin/dashboard`。
- 销售额累计已支付订单（待发货 + 待收货 + 已完成），折线图按订单创建月份聚合最近 12 个月。
- 订单数量柱状图包含全部状态的订单数量；图表由 ECharts 根据后端数据动态渲染。
- 最近订单表格可直接点击跳转到订单管理并按订单号搜索。

### 7.6 界面设计

- 品牌色为墨绿 `#1f5c4a`、暖橙 `#dd8a58`、米白 `#f6f3ec`，前台偏生活选物风格，后台保留参考项目“顶部栏 + 侧边菜单 + 内容区”的管理布局，但进行了统一视觉升级。
- 前台商品卡片、购物车、结算、订单详情等均使用组件化拆分，桌面端与移动端均可完整浏览。
- 管理后台使用 ECharts 图表、树形表格、可预览图片与表单弹窗，延续参考项目的核心交互方式。

---

## 8. 接口清单

所有 JSON 接口均在 `/api` 下。除公开接口外，需要请求头：

```http
Authorization: Bearer <token>
```

### 8.1 公开接口与会员接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 健康检查（同时查询数据库） |
| GET | `/api/home` | 首页分类、热门商品、新品 |
| GET | `/api/categories` | 两级分类树 |
| GET | `/api/products` | 商品列表：`page`、`pagesize`、`keyword`、`category_id`、`sort` |
| GET | `/api/products/{id}` | 商品详情与同类推荐 |
| POST | `/api/auth/register` | 会员注册（自动登录） |
| POST | `/api/auth/login` | 会员登录 |
| GET / PUT | `/api/me` | 获取 / 修改个人资料 |
| POST | `/api/me/password` | 修改密码（需原密码） |
| POST | `/api/upload` | 会员上传头像（multipart，字段 `file`） |
| GET / POST | `/api/cart` | 获取购物车 / 加入购物车 |
| PUT / DELETE | `/api/cart/{item_id}` | 修改数量 / 移除 |
| DELETE | `/api/cart` | 清空购物车 |
| POST | `/api/orders` | 从购物车下单；携带 `buy_now: {product_id, quantity}` 时直接购买 |
| GET | `/api/orders` | 我的订单：`status`、`page`、`pagesize` |
| GET | `/api/orders/summary` | 我的各状态订单数量 |
| GET | `/api/orders/{id}` | 订单详情 |
| POST | `/api/orders/{id}/pay` | 模拟支付 |
| POST | `/api/orders/{id}/cancel` | 取消待支付订单 |
| POST | `/api/orders/{id}/confirm` | 确认收货 |

### 8.2 后台接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/admin/login` | 管理员登录 |
| GET | `/api/admin/admin` | 当前管理员资料 |
| POST | `/api/admin/admin/changePassword` | 修改密码（需原密码） |
| POST | `/api/admin/admin/changeAvatar` | 更新头像路径 |
| POST | `/api/admin/upload/picture` | 上传图片（`file` + `type`） |
| GET | `/api/admin/dashboard` | 仪表盘统计与最近订单 |
| GET | `/api/admin/category/list` | 分类平铺列表 |
| GET | `/api/admin/category?id=` | 单个分类 |
| POST | `/api/admin/category/add` | 新增分类 |
| POST | `/api/admin/category/save` | 修改分类 |
| POST | `/api/admin/category/del` | 删除分类 |
| GET | `/api/admin/goods/list` | 商品列表：`keyword`、`category_id`、`on_sale` |
| GET | `/api/admin/goods?id=` | 单个商品 |
| POST | `/api/admin/goods/add` | 新增商品 |
| POST | `/api/admin/goods/save` | 修改商品 |
| POST | `/api/admin/goods/status` | 上架 / 下架 |
| POST | `/api/admin/goods/del` | 删除商品 |
| GET | `/api/admin/order/list` | 订单列表：`status`、`keyword` |
| GET | `/api/admin/order?id=` | 订单详情 |
| POST | `/api/admin/order/ship` | 发货 |
| POST | `/api/admin/order/cancel` | 取消待支付订单 |
| GET | `/api/admin/user/list` | 会员列表：`keyword` |
| POST | `/api/admin/user/status` | 启用 / 禁用会员 |
| GET | `/uploads/{path}` | 访问上传图片 |

---

## 9. 测试与验收

### 9.1 后端接口测试

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_api.py -q
```

本次验证结果：

```text
....                                                                     [100%]
4 passed in 7.77s
```

测试覆盖：

- 公开目录、搜索、分类筛选、详情、未登录与角色越权拦截。
- 注册 / 登录、购物车新增与数量修改、下单扣库存、支付累计销量、后台发货、确认收货、直接购买、取消返还库存。
- 后台分类 / 商品增删改查、分类有商品不可删、非二级分类不可挂商品、上下架。
- 会员禁用后旧令牌失效、重新启用后可登录。
- 图片上传、上传文件可访问、非法上传类型被拒绝。

> 测试会在运行时创建使用随机密码的临时管理员与测试会员，不依赖仓库中的固定账号凭据。测试会向数据库写入测试会员、测试订单等数据，录屏或答辩前请重新导入 `database/init.sql`，恢复干净的演示数据。

### 9.2 浏览器端到端走查

已在 Windows + Chrome 159（1440×1000 桌面；390×844 移动端）上使用真实浏览器完成：

1. 首页加载、分类入口、精选商品。
2. 使用会员账号登录（登录凭据由项目维护者单独提供）→ 商品详情 → 加入购物车 → 购物车数量 +1。
3. 去结算 → 填写收货地址 → 提交订单 → 模拟支付。
4. 管理员登录 → 仪表盘图表 → 分类 / 商品 / 会员 / 个人中心页面。
5. 后台按订单号搜索 → 发货 → 顾客确认收货 → 订单变为“已完成”。
6. 订单列表状态筛选、分类筛选、站内搜索、注册新会员。
7. 移动端商城首页、商品列表、商品详情；后台移动端抽屉菜单。

结果：流程全部通过；浏览器控制台无异常、无 error / warning；前端生产构建（`npm run build`）均通过。

### 9.3 页面截图

| 页面 | 截图 |
| --- | --- |
| 顾客商城首页 | ![首页](docs/screenshots/storefront-home.png) |
| 商品列表 | ![商品列表](docs/screenshots/storefront-products.png) |
| 商品详情 | ![商品详情](docs/screenshots/storefront-product-detail.png) |
| 购物车 | ![购物车](docs/screenshots/storefront-cart.png) |
| 后台数据概览 | ![后台仪表盘](docs/screenshots/admin-dashboard.png) |
| 后台分类管理 | ![分类管理](docs/screenshots/admin-category.png) |
| 后台商品管理 | ![商品管理](docs/screenshots/admin-goods.png) |
| 后台订单管理 | ![订单管理](docs/screenshots/admin-orders.png) |

更多截图（登录、注册、订单、个人中心、设置、移动端等）见 [docs/screenshots](docs/screenshots)。

---

## 10. 参考压缩包知识点的复用与改造

| 参考项目中的知识点 | 在本项目中的落地 |
| --- | --- |
| Vue 3 + Vite + Element Plus 项目结构 | 前台与后台均沿用单文件组件、`src/api`、`src/pages`、`src/router`、`src/stores` 分层 |
| 登录页与管理员信息 | 重做后台登录页，保留居中表单、表单校验、登录成功存 token 并跳转的流程 |
| Pinia 持久化 | 保留 Pinia + localStorage 持久化思路，改为轻量手写持久化，去掉额外的插件依赖 |
| Axios 请求 / 响应拦截器 | 两个前端均实现统一的 `{errno, errmsg, data}` 处理、JWT 注入和 `errno = 2` 自动跳转登录 |
| 后台布局、侧边菜单、Header | 继续采用顶部栏 + 侧边菜单 + 内容区，并增加移动端抽屉菜单 |
| 分类树形表格 | 保留平铺数据在前端转换为 `children` 树的思路，补全了新增 / 编辑 / 删除、图片上传和后端校验 |
| 商品列表与编辑弹窗组件 | 保留分页表格 + 独立编辑组件，补全搜索 / 筛选、上下架、主图与相册上传、后端接口 |
| 文件上传 | 保留 Element Plus `el-upload` + 自定义后端上传接口，增加格式 / 大小限制与随机文件名 |
| ECharts 图表 | 用真实 `/api/admin/dashboard` 数据替换写死数据，绘制近 12 个月销售额折线图与订单数柱状图 |
| 个人中心 | 保留头像上传、密码修改功能，增加原密码校验与修改后重新登录 |

---

## 11. 已知限制与可扩展方向

本系统定位为课程设计演示项目，以下内容有意简化或未实现：

- 支付为“模拟支付”，没有接入微信 / 支付宝、支付回调、退款与对账。
- 没有真实物流对接，发货仅记录状态与时间，无运单号、物流轨迹。
- 管理员为单角色，未实现 RBAC 多角色与权限点配置；修改密码后旧 JWT 在过期前仍可能被服务端接受（前端会强制退出）。
- 收货地址为下单时手填，未实现地址簿、默认地址与运费模板；全场包邮。
- 商品未实现 SKU 多规格、优惠券、秒杀、评价、收藏、搜索历史与推荐算法。
- 订单明细只展示已下架 / 库存不足提示，未实现“部分结算”或“失效商品一键清理”。
- 图片仅做扩展名与大小校验，未做图片内容安全检测；演示环境 CORS 默认放开，生产环境应限制来源。
- 未实现高并发压测、缓存、消息队列、分布式部署；但下单链路对库存行使用行锁，满足单机演示场景。
- 前端使用 Element Plus 全量引入 + 图标全量注册，构建包偏大；后续可改为按需引入。

可以扩展的方向：接入真实支付沙箱、增加优惠券与满减、引入 RBAC 权限管理、加入商品评价和收藏、添加订单超时自动取消任务、把图片迁到对象存储、增加 Docker Compose 一键部署。

---

## 12. 常见问题

**1. 访问前端时提示“网络异常，请确认后端服务已启动”**

先确认后端 5000 端口已启动，浏览器直接访问 <http://127.0.0.1:5000/api/health> 能返回数据；同时确认是在 `mall-web` / `mall-admin` 中通过 `npm run dev` 启动（需要 Vite 代理）。

**2. 后端启动报 `Access denied for user ...`**

检查 `backend/.env` 中的 `DB_USER`、`DB_PASSWORD` 是否与当前 MySQL 一致；特殊字符无需手动转义，代码会处理连接串编码。

**3. 前端登录后刷新页面仍然登录，但接口返回 errno 2**

说明 Token 已过期或账号被后台禁用；前端会自动清理登录态并跳转登录页。重新登录即可。

**4. 端口被占用**

三个服务的端口分别为 5000、5173、5174。关闭占用进程后重启；`mall-web/vite.config.js` 与 `mall-admin/vite.config.js` 中设置了 `strictPort: true`，端口被占用时会直接报错提示，而不会悄悄切换端口。

**5. 演示数据乱了，想重新开始**

重新执行 `scripts/init-db.ps1`（或手动导入 `database/init.sql`）。会清空并重建 `qingchuan_mall` 的业务表和演示数据，请谨慎操作。

**6. 更换电脑或移动项目目录后前端无法启动**

当前目录里的 `node_modules` 是在本机安装的，路径迁移后其中的链接可能失效。请删除两个前端项目的 `node_modules` 后重新执行 `npm install`；后端同理，建议在新的位置重新创建 `.venv` 并安装 `requirements.txt`。不要把 `.env` 中的真实数据库密码提交到公开仓库。

**7. npm 安装依赖较慢**

本项目锁定的是 2026 年可用的稳定版本，初次安装需要访问 npm 源；如果所在网络访问官方源较慢，可以按课程环境要求配置镜像源后再安装。

---

## 13. 课程设计报告

完整课程设计报告（含需求分析、架构设计、数据库设计、实现说明、测试与总结）见：

- [晴川优品电商系统课程设计报告.docx](docs/晴川优品电商系统课程设计报告.docx)
- [课程设计报告 PDF 预览版](docs/晴川优品电商系统课程设计报告.pdf)

报告共 38 页，包含摘要、目录、7 章正文、参考文献与附录，封面姓名、学号、班级等个人信息请按实际情况填写。

---

## 14. 图片与素材说明

- 商品与场景图片来自 Unsplash（<https://unsplash.com>），仅用于课程设计演示与学习交流；图片版权归原作者所有。
- 页面中的品牌名称、商品名称、价格、订单和用户均为演示用虚构数据。
- 本项目为课程设计作品，支付、物流、售后均为教学模拟，不构成真实交易。

---

**最后更新：2026-12-15**
