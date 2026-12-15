"""Content for the Qingchuan Mall course design report."""
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from docx_helpers import (
    ACCENT,
    BODY_GRAY,
    BRAND,
    BRAND_DEEP,
    MUTED,
    add_code,
    add_cover,
    add_figure,
    add_table,
    add_toc,
    body,
    bullet,
    h1,
    h2,
    h3,
    set_run_font,
    setup_document,
    step,
)

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
SHOTS = DOCS / "screenshots"
DIAGRAMS = DOCS / "diagrams"

OUTLINE = [
    ("摘 要", 1),
    ("Abstract", 1),
    ("第1章 绪论", 1),
    ("1.1 研究背景与意义", 2),
    ("1.2 主要工作与技术路线", 2),
    ("1.3 参考项目分析与复用", 2),
    ("1.4 报告结构安排", 2),
    ("第2章 需求分析", 1),
    ("2.1 可行性分析", 2),
    ("2.2 用户角色与权限边界", 2),
    ("2.3 功能需求分析", 2),
    ("2.4 非功能需求分析", 2),
    ("2.5 核心业务流程", 2),
    ("第3章 系统总体设计", 1),
    ("3.1 总体架构设计", 2),
    ("3.2 技术选型", 2),
    ("3.3 功能模块划分", 2),
    ("3.4 接口与交互设计", 2),
    ("3.5 开发与运行环境", 2),
    ("第4章 数据库设计", 1),
    ("4.1 概念结构设计", 2),
    ("4.2 逻辑结构设计", 2),
    ("4.3 关键约束与索引设计", 2),
    ("4.4 演示数据设计", 2),
    ("第5章 系统详细实现", 1),
    ("5.1 后端核心实现", 2),
    ("5.2 顾客商城实现", 2),
    ("5.3 管理后台实现", 2),
    ("5.4 关键问题与解决", 2),
    ("第6章 系统测试", 1),
    ("6.1 测试环境与测试策略", 2),
    ("6.2 后端接口测试", 2),
    ("6.3 浏览器端到端测试", 2),
    ("6.4 缺陷修复与回归", 2),
    ("6.5 测试结论", 2),
    ("第7章 总结与展望", 1),
    ("7.1 工作总结", 2),
    ("7.2 不足与展望", 2),
    ("参考文献", 1),
    ("附录A 运行与初始化说明", 1),
]


# ---------------------------------------------------------------------------
# Front matter
# ---------------------------------------------------------------------------

def add_chinese_abstract(doc):
    h1(doc, "摘 要")
    body(
        doc,
        "随着移动互联网与数字消费的发展，电子商务系统已成为 Web 应用开发中最具代表性的综合实践场景之一。"
        "本课程设计以“晴川优品”生活好物商城为对象，设计并实现了一套前后台分离的电商系统。系统前端使用 Vue 3、"
        "Vite、Element Plus、Pinia、Vue Router 与 Axios，由顾客商城和管理后台两个独立应用组成；后端使用 Python Flask "
        "与 SQLAlchemy 提供 RESTful API；数据库采用 MySQL 8，共设计管理员、会员、分类、商品、购物车、订单和订单明细"
        "7 张业务表。",
    )
    body(
        doc,
        "系统实现了会员注册登录、商品浏览与搜索、购物车、立即购买、订单提交、模拟支付、后台发货、确认收货与取消订单"
        "等完整交易链路，并采用 JWT 完成身份认证，使用数据库事务与行级锁保证下单时的库存一致性。管理后台提供两级分类"
        "维护、商品与相册管理、订单处理、会员启停和基于 ECharts 的真实数据统计。项目参考并完善了课程提供的两份 Vue 3"
        "“微商城”脚手架，在保留其分层结构、Element Plus 组件、Axios 拦截器、分类树与上传等实现思路的基础上，补齐了"
        "接口、页面和业务逻辑。测试结果表明，系统功能完整、数据一致、界面清晰，能够满足课程设计与演示要求。",
    )
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(10)
    lead = p.add_run("关键词：")
    set_run_font(lead, east_font="黑体", size=10.5, bold=True, color=BRAND_DEEP)
    run = p.add_run("Vue 3；Flask；MySQL；JWT；电商系统；前后端分离")
    set_run_font(run, size=10.5)


def add_english_abstract(doc):
    h1(doc, "Abstract")
    body(
        doc,
        "With the growth of digital consumption, e-commerce systems have become a representative comprehensive "
        "practice for Web application development. This course project designs and implements an e-commerce system "
        "named Qingchuan Select with a front-end/back-end separated architecture. The front end is built with Vue 3, "
        "Vite, Element Plus, Pinia, Vue Router and Axios, and consists of a customer mall and an administration "
        "console. The back end is implemented with Python Flask and SQLAlchemy, exposing RESTful APIs to a MySQL 8 "
        "database with seven tables: administrators, users, categories, products, cart items, orders and order items.",
    )
    body(
        doc,
        "The system supports member registration and login, product browsing and search, a shopping cart, direct "
        "purchase, checkout, simulated payment, shipment, receipt confirmation and order cancellation. JWT-based "
        "authentication separates customer and administrator identities, while database transactions and row-level "
        "locks keep stock consistent during checkout. The administration console provides two-level category "
        "maintenance, product and album management, order processing, member activation control and real dashboards "
        "powered by ECharts. By reusing and completing two provided Vue 3 scaffolds, the project follows their layered "
        "structure, Element Plus components, Axios interceptors, category tree and upload workflow. Tests show that "
        "the system is complete, consistent and suitable for course design demonstration.",
    )
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(10)
    lead = p.add_run("Keywords: ")
    set_run_font(lead, ascii_font="Arial", east_font="Arial", size=10.5, bold=True, color=BRAND_DEEP)
    run = p.add_run("Vue 3; Flask; MySQL; JWT; e-commerce; front-end/back-end separation")
    set_run_font(run, ascii_font="Arial", east_font="Arial", size=10.5)


# ---------------------------------------------------------------------------
# Chapter 1
# ---------------------------------------------------------------------------

def add_chapter1(doc):
    h1(doc, "第1章 绪论")

    h2(doc, "1.1 研究背景与意义")
    body(
        doc,
        "电子商务是互联网技术与传统商业深度融合的产物。随着移动支付、物流体系和移动终端的普及，消费者已经习惯在"
        "线上完成商品浏览、比较、下单和支付。对于计算机相关专业的学生而言，电商系统涵盖了前端交互、后端服务、"
        "数据库设计、身份认证、事务处理与软件测试等多个知识点，是检验综合应用能力的合适载体。",
    )
    body(
        doc,
        "本课程设计选择生活好物类电商作为主题，命名为“晴川优品”。系统不追求大型平台的复杂功能，而是聚焦一条真实"
        "可演示的交易闭环，力求在有限的课程周期内做到模块完整、数据真实、交互清晰、代码可读。通过该课题，一方面"
        "可以巩固 Vue 3 组件化开发、Flask 接口设计、MySQL 数据建模等课程知识；另一方面也能训练从需求、设计、编码"
        "到测试的完整软件工程思维。",
    )

    h2(doc, "1.2 主要工作与技术路线")
    body(
        doc,
        "本课程设计完成的主要工作包括：分析顾客与管理员的角色与功能需求；设计包含 7 张业务表的 MySQL 数据库；"
        "使用 Flask 实现认证、分类、商品、购物车、订单、会员和统计接口；使用 Vue 3 实现顾客商城与管理后台两个"
        "前端应用；编写 pytest 接口集成测试，并使用真实浏览器完成端到端走查。",
    )
    body(
        doc,
        "技术路线上，前端与后端通过 HTTP JSON 交互，所有接口统一返回 {errno, errmsg, data} 结构；前端使用 Vue 3[1] 与 "
        "Element Plus[2]，通过 Axios[8] 拦截器自动附加 JWT 并处理业务错误；后端使用 Flask[3]、Flask-SQLAlchemy[4] 与 "
        "SQLAlchemy[5] 访问 MySQL[6]，使用 PyJWT[7] 签发和校验令牌；开发"
        "环境下由 Vite 将 /api 与 /uploads 请求代理至 Flask，避免跨域配置带来的额外复杂度。数据库使用 InnoDB 引擎"
        "和 utf8mb4 字符集，金额采用 DECIMAL 类型，订单与订单明细通过外键保持引用关系。",
    )

    h2(doc, "1.3 参考项目分析与复用")
    body(
        doc,
        "课程提供的“前端.zip”与“后台.zip”[11] 都是基于 Vue 3、Vite 和 Element Plus 的“微商城”后台脚手架，二者包含相同"
        "的布局、登录、个人中心和仪表盘页面。不同之处在于，“后台.zip”包含分类管理、商品管理以及对应的编辑组件和"
        "上传逻辑，而“前端.zip”中的分类页与商品页仍是占位文本；两份工程的仪表盘图表数据均为写死数据，后端接口"
        "也尚未提供。",
    )
    body(
        doc,
        "本项目保留了参考工程“Vue 3 单文件组件 + Element Plus + Pinia + Axios + 路由懒加载”的组织方式，同时补全了"
        "缺失的页面与真实业务接口。参考项目中使用的 Pinia 持久化插件被替换为轻量手写 localStorage 同步，以减少额外"
        "依赖并便于控制存储结构；接口路径从前端写死的 8360 端口改为 Vite 代理的 /api，令牌由自定义 jwt 请求头改为"
        "标准的 Authorization: Bearer 形式，同时在服务端保留对 jwt 请求头的兼容。",
    )
    add_table(
        doc,
        "表1-1 参考项目知识点与本系统的对应关系",
        ["参考项目中的知识点", "主要位置", "本系统中的落地方式"],
        [
            ["Vue 3 + Vite 工程结构", "package.json、main.js、index.html", "保留两个独立应用的结构，升级并锁定 Vue 3.5、Vite 7 与 Element Plus 2.14"],
            ["登录与令牌保存", "pages/Login.vue、stores/token.js", "改为 JWT 登录，Pinia 保存 token 与用户信息并持久化到 localStorage"],
            ["Axios 请求 / 响应拦截", "api/index.js、utils/request.js", "统一处理 {errno, errmsg, data}，注入 JWT，errno=2 时清理登录态并跳转登录"],
            ["后台布局与菜单", "pages/Index.vue、Aside.vue、Header.vue", "保留顶部栏 + 侧边菜单 + 内容区，新增页面标题、移动端抽屉与退出确认"],
            ["分类树与编辑弹窗", "Category.vue、CategoryEdit.vue", "沿用平铺列表转树形数据的做法，补全新增、编辑、删除、图片上传及两级校验"],
            ["商品列表与编辑组件", "Goods.vue、GoodsEdit.vue", "补全搜索筛选、分页、上下架、主图与相册上传，对接真实接口"],
            ["图片上传", "el-upload 与 /admin/upload/picture", "后端实现随机文件名、格式与大小校验、类型目录，前端支持预览与替换"],
            ["ECharts 仪表盘", "subpages/Index.vue", "使用后端真实统计替换静态数组，展示近 12 个月销售额与订单数"],
            ["个人中心", "Setting.vue", "保留头像上传与密码修改，增加原密码校验、修改后重新登录，并记录上次登录信息"],
        ],
        widths=[3.9, 4.6, 7.2],
    )
    body(
        doc,
        "需要说明的是，两份压缩包只包含前端脚手架，没有 Flask 后端和 SQL 文件。因此，后端服务、数据库、顾客商城"
        "以及完整的业务闭环都需要在本课程设计中实现；这也是本报告后续章节的重点。",
    )

    h2(doc, "1.4 报告结构安排")
    body(
        doc,
        "第 1 章介绍课题背景、主要工作与参考项目情况；第 2 章进行需求分析；第 3 章给出系统总体架构、技术选型、"
        "模块划分和接口设计；第 4 章完成数据库概念结构、逻辑结构与约束设计；第 5 章说明后端、顾客商城和管理后台"
        "的关键实现；第 6 章介绍测试过程、结果与缺陷修复；第 7 章总结全文并讨论后续改进方向。",
    )


# ---------------------------------------------------------------------------
# Chapter 2
# ---------------------------------------------------------------------------

def add_chapter2(doc):
    h1(doc, "第2章 需求分析")

    h2(doc, "2.1 可行性分析")
    body(
        doc,
        "技术可行性：Vue 3、Element Plus、Flask、SQLAlchemy 和 MySQL 都是成熟的开源技术，文档完善、社区活跃；"
        "开发所需工具均可在普通个人计算机上安装运行，课程提供的脚手架也降低了前端起步成本。",
    )
    body(
        doc,
        "经济可行性：项目全部使用开源软件与本地环境，不需要采购服务器、支付接口或第三方服务，演示成本低。",
    )
    body(
        doc,
        "操作可行性：系统采用浏览器访问方式，顾客端页面以商品浏览和下单流程为主线，后台提供清晰的导航与表格操作；"
        "项目附带初始化脚本和测试脚本，便于课堂演示和验收。",
    )

    h2(doc, "2.2 用户角色与权限边界")
    body(
        doc,
        "系统面向三类访问者：未登录游客、注册会员和管理员。游客可以浏览商品与分类并注册会员；会员在此基础上可以使用"
        "购物车、提交订单、支付和查看订单；管理员通过独立的后台入口登录，管理分类、商品、订单和会员。顾客与管理员"
        "使用不同的登录接口和 JWT 角色声明，管理后台接口会拒绝顾客令牌，反之亦然。",
    )
    add_table(
        doc,
        "表2-1 用户角色与权限边界",
        ["角色", "访问入口", "主要权限"],
        [
            ["游客", "顾客商城", "浏览首页、分类、商品列表与详情，提交注册或登录"],
            ["会员", "顾客商城", "维护个人资料与头像，管理购物车，提交订单，模拟支付，取消待支付订单，确认收货"],
            ["管理员", "管理后台", "登录后台，维护分类与商品，处理订单，启用 / 禁用会员，上传图片，查看统计数据"],
        ],
        widths=[2.4, 3.2, 10.0],
        center_cols=[0, 1],
    )

    h2(doc, "2.3 功能需求分析")
    body(
        doc,
        "顾客商城的核心需求围绕“找到商品—加入购物车或立即购买—填写收货信息—完成支付—查看订单”展开。商品数据"
        "来自数据库而非静态页面，购物车与订单数据按会员隔离，下单金额由后端根据商品价格重新计算。",
    )
    add_table(
        doc,
        "表2-2 顾客商城功能需求",
        ["模块", "功能要求", "业务规则"],
        [
            ["账号", "注册、登录、退出；修改昵称、手机号、头像和密码", "用户名 3~20 位字母数字下划线；密码 6~32 位；头像格式与大小受限"],
            ["首页", "展示分类、本周精选、新品和服务承诺", "分类与商品均由公开接口返回"],
            ["商品列表", "分类筛选、关键词搜索、销量 / 价格 / 最新排序、分页", "默认展示上架商品；点击一级分类时包含其二级分类商品"],
            ["商品详情", "展示主图、相册、价格、规格、库存、销量、同类推荐", "已下架商品对外不可访问；库存为 0 时禁止购买"],
            ["购物车", "加入、改数量、移除、清空、金额小计", "数量不能超过库存；下架或库存不足商品会提示并阻止结算"],
            ["下单与支付", "填写收货信息；购物车结算或立即购买；模拟支付", "后端计算总价；下单即预占库存；支付成功后累计销量"],
            ["订单", "订单列表、状态筛选、详情、取消、确认收货", "只有待支付订单能取消；已支付订单待管理员发货后才能确认收货"],
            ["个人中心", "资料、头像、密码、订单数量概览", "修改密码需要验证原密码，成功后要求重新登录"],
        ],
        widths=[2.2, 7.4, 6.0],
    )
    body(
        doc,
        "管理后台以运营人员的日常工作为主线：快速了解店铺概况、维护分类和商品、处理订单、查看会员，并完成自己的"
        "账号设置。数据概览中的销售额与订单数必须由真实订单计算，不能使用写死数据。",
    )
    add_table(
        doc,
        "表2-3 管理后台功能需求",
        ["模块", "功能要求", "业务规则"],
        [
            ["登录与鉴权", "管理员登录、JWT 鉴权、记录最近登录时间与 IP", "后台令牌与顾客令牌隔离；未登录不能访问后台接口"],
            ["数据概览", "商品 / 分类 / 会员 / 订单数、销售额、近 12 个月图表、最近订单", "销售额只统计已支付订单；图表按数据库数据动态生成"],
            ["分类管理", "两级分类树展示、新增、编辑、删除、分类图片上传", "只支持两级；存在子分类或商品时不可删除；同级不能重名"],
            ["商品管理", "搜索、分类 / 状态筛选、分页、新增、编辑、删除、上下架", "商品只能挂在二级分类；价格、库存、划线价需合法；相册最多 6 张"],
            ["订单管理", "按状态 / 关键词查询、查看详情、发货、取消待支付订单", "只有待发货订单能发货；取消待支付订单会返还库存"],
            ["会员管理", "搜索、分页、查看订单数和累计消费、启用 / 禁用会员", "禁用后旧令牌立即失效，会员不能继续登录"],
            ["个人中心", "管理员头像上传、修改密码、查看最近登录信息", "修改密码需验证原密码，成功后重新登录"],
        ],
        widths=[2.4, 7.4, 5.8],
    )

    h2(doc, "2.4 非功能需求分析")
    add_table(
        doc,
        "表2-4 非功能需求",
        ["类型", "要求", "实现思路"],
        [
            ["安全性", "密码不可明文存储；接口按角色隔离；上传文件类型受限", "Werkzeug scrypt 密码哈希、JWT 角色校验、上传类型与大小限制"],
            ["数据一致性", "下单不超卖；取消订单库存可返还；订单明细不因商品删除而丢失", "事务、SELECT ... FOR UPDATE 行锁、外键与商品快照"],
            ["易用性", "页面信息层级清楚；错误提示明确；常用操作有二次确认", "统一提示文案、删除 / 发货确认弹窗、登录失效自动跳转"],
            ["可维护性", "前后端结构清晰；重复逻辑集中处理", "Flask 蓝图与应用工厂、统一序列化、前端 API / store / 组件分层"],
            ["兼容性与响应式", "主流桌面浏览器可用；手机可完成浏览", "Vue 3 + Element Plus，响应式布局，关键页面在 390px 宽度下检查"],
        ],
        widths=[2.9, 6.4, 6.3],
    )
    body(
        doc,
        "受课程设计周期限制，系统不接入真实支付网关，支付操作简化为服务端状态变更；也不实现物流轨迹、退款、优惠券"
        "和商品评价等扩展功能。这些取舍将在第 7 章进一步讨论。",
    )

    h2(doc, "2.5 核心业务流程")
    body(doc, "顾客侧的主要流程如下：")
    step(doc, 1, "游客浏览首页、分类或搜索结果，进入商品详情查看价格、库存与规格；如需购买则先注册或登录。", "浏览与选购：")
    step(doc, 2, "登录会员在商品详情加入购物车，或在购物车中调整数量；也可点击“立即购买”直接进入结算页。", "加入购物车 / 立即购买：")
    step(doc, 3, "填写收货人、联系电话、收货地址和备注，提交订单。后端锁定商品、校验库存并生成待支付订单。", "确认订单：")
    step(doc, 4, "在订单详情页点击“立即支付（模拟）”，确认后订单变为待发货，商品销量累计。", "模拟支付：")
    step(doc, 5, "管理员在后台看到待发货订单并发货，订单变为待收货；会员收到商品后确认收货，订单完成。", "发货与收货：")
    body(
        doc,
        "管理员侧流程相对固定：登录后台，查看仪表盘和待发货提醒，维护分类与商品，处理订单并管理会员。若管理员或"
        "会员在待支付阶段取消订单，系统会返还已预占的库存。整个系统围绕订单状态形成闭环，下一章的模块划分和"
        "接口设计均以此为基础。",
    )


# ---------------------------------------------------------------------------
# Chapter 3
# ---------------------------------------------------------------------------

def add_chapter3(doc):
    h1(doc, "第3章 系统总体设计")

    h2(doc, "3.1 总体架构设计")
    body(
        doc,
        "系统采用前后端分离的 B/S 架构，整体分为浏览器端、Flask REST API 与数据层三部分，如图 3-1 所示。顾客商城"
        "与管理后台是两个独立的 Vue 3 应用，分别运行在 5173 和 5174 端口；它们通过 HTTP 请求访问 Flask 提供的"
        "JSON 接口，由 Flask 通过 SQLAlchemy 操作 MySQL 数据库和本地图片目录。",
    )
    add_figure(doc, DIAGRAMS / "architecture.png", "图3-1 系统总体架构图", width_cm=15.8)
    body(
        doc,
        "开发环境下，Vite 开发服务器将 /api 和 /uploads 请求代理到 127.0.0.1:5000，避免浏览器跨域问题，也让前端"
        "无需关心端口变化。后端的静态文件路由 /uploads/** 直接提供商品图、分类图、头像等图片。若以后将前端构建为"
        "静态资源单独部署，可以通过 VITE_API_BASE 和 VITE_FILE_BASE 指定后端地址。",
    )
    body(
        doc,
        "在职责划分上，Flask 负责参数校验、权限判断、事务处理与统一错误响应；Vue 端负责页面渲染、交互状态和展示"
        "逻辑。金额、库存、订单状态等关键数据只在后端计算和修改，前端提交的金额或状态字段不会被信任。",
    )

    h2(doc, "3.2 技术选型")
    add_table(
        doc,
        "表3-1 主要技术选型",
        ["层次", "技术", "版本", "选用理由"],
        [
            ["前端框架", "Vue 3", "3.5.46", "组合式 API 与响应式系统适合组件化开发，参考工程也基于 Vue 3"],
            ["构建工具", "Vite", "7.3.8", "启动快、配置简洁，内置开发代理与生产构建"],
            ["UI 组件库", "Element Plus", "2.14.9", "提供表格、表单、弹窗、上传、分页等后台常用组件"],
            ["状态与路由", "Pinia / Vue Router", "3.0.4 / 4.6.5", "集中管理登录态、购物车与页面导航"],
            ["请求与图表", "Axios / ECharts", "1.12.2 / 5.6.0", "拦截器统一处理接口响应；ECharts 绘制统计图表"],
            ["后端框架", "Flask", "3.1.0", "轻量、灵活，适合课程设计中快速实现 REST API"],
            ["ORM / 驱动", "Flask-SQLAlchemy / PyMySQL", "3.1.1 / 1.1.1", "模型化访问 MySQL，连接池与事务支持完善"],
            ["认证", "PyJWT", "2.10.1", "签发与校验 HS256 JWT，适合前后端分离登录"],
            ["数据库", "MySQL", "8.1.0", "InnoDB 事务、行级锁、外键和 JSON 字段满足业务需求"],
        ],
        widths=[2.3, 4.3, 2.4, 6.6],
    )

    h2(doc, "3.3 功能模块划分")
    body(
        doc,
        "系统按应用拆分为三个工程，每个工程内部再按职责划分模块。这样的划分让顾客端与后台可以独立开发、独立启动，"
        "也便于后续分别部署。",
    )
    add_table(
        doc,
        "表3-2 系统模块划分",
        ["应用", "主要模块", "职责"],
        [
            ["mall-web", "首页、商品、购物车、结算、订单、个人中心、登录注册", "面向顾客提供浏览、购买、支付模拟与订单管理"],
            ["mall-admin", "登录、数据概览、分类、商品、订单、会员、个人中心", "面向管理员提供商品运营和订单处理能力"],
            ["backend", "public、auth、cart、orders", "公开目录、会员认证、购物车与订单接口"],
            ["backend", "admin_auth、admin_catalog、admin_manage", "管理员认证、后台目录维护、订单 / 会员管理与统计"],
            ["database", "init.sql、7 张业务表、演示数据", "提供一致的持久化结构和可重复的初始化脚本"],
        ],
        widths=[2.4, 5.6, 7.6],
    )
    body(
        doc,
        "后端采用 Flask 蓝图划分路由，每个蓝图对应一个功能域；订单状态变更、库存锁定等跨表逻辑集中在 services.py 中，"
        "避免路由函数过于庞大。前端按照 api、stores、router、components、pages、layouts 组织，接口函数、状态、路由和"
        "页面职责清楚。",
    )

    h2(doc, "3.4 接口与交互设计")
    body(
        doc,
        "所有 JSON 接口返回统一结构，前端只需在一个拦截器中处理成功提示、错误提示和登录失效。成功与失败响应的"
        "示例如下：",
    )
    add_code(
        doc,
        "代码3-1 统一响应结构示例",
        [
            '{ "errno": 0, "errmsg": "订单提交成功，请尽快完成支付", "data": { "id": 10, "status": "pending_payment" } }',
            '{ "errno": 1, "errmsg": "库存不足，当前仅剩 3 件", "data": null }',
            '{ "errno": 2, "errmsg": "登录已过期，请重新登录", "data": null }',
        ],
    )
    body(
        doc,
        "errno 的取值约定如表 3-3。对于已经识别的业务错误，接口返回 HTTP 200，由响应体中的 errno 区分成功与失败；"
        "仅当请求体过大、服务器内部异常等情况才使用 4xx / 5xx 状态码，并且同样尽量返回 JSON 结构。",
    )
    add_table(
        doc,
        "表3-3 业务状态码约定",
        ["errno", "含义", "前端处理"],
        [
            ["0", "成功", "展示 errmsg 中的成功提示（如有），返回 data"],
            ["1", "业务错误（参数、库存、账号状态等）", "展示服务端 errmsg，停留在当前页面"],
            ["2", "未登录、令牌过期或身份不匹配", "清理登录态并跳转登录页，记录原页面地址"],
            ["4", "资源不存在（商品、分类、订单等）", "展示错误提示，页面显示空状态"],
        ],
        widths=[1.8, 7.0, 6.8],
        center_cols=[0],
    )
    body(
        doc,
        "登录成功后，后端签发包含 sub（用户 ID）和 role（user 或 admin）的 JWT，有效期为 7 天。前端在请求头中携带 "
        "Authorization: Bearer <token>，服务端基于 PyJWT[7] 通过 auth_required(role) 装饰器完成解析、过期检查、角色匹配和账号状态"
        "检查；为了兼容参考项目，读取令牌时也兼容 jwt 请求头。",
    )
    add_table(
        doc,
        "表3-4 接口分组",
        ["分组", "路径前缀", "说明 / 示例"],
        [
            ["公开目录", "/api", "/home、/categories、/products、/products/{id}、/health"],
            ["会员认证", "/api/auth、/api/me", "注册、登录、获取 / 修改资料、修改密码、上传头像"],
            ["购物车", "/api/cart", "查询、新增、修改数量、移除、清空"],
            ["订单", "/api/orders", "提交、列表、汇总、详情、支付、取消、确认收货"],
            ["后台认证", "/api/admin", "登录、管理员资料、修改密码 / 头像、图片上传"],
            ["后台管理", "/api/admin", "dashboard、category、goods、order、user 等资源接口"],
        ],
        widths=[2.3, 4.1, 9.2],
    )
    body(
        doc,
        "接口命名遵循资源与动作分离的思路：查询使用 GET，新增和状态操作使用 POST，购物车修改使用 PUT，删除使用 "
        "DELETE。列表接口通过 page、pagesize、keyword、category_id、status 等查询参数实现分页与筛选；后台接口"
        "统一要求管理员令牌，会员接口统一要求会员令牌，不允许交叉访问。",
    )

    h2(doc, "3.5 开发与运行环境")
    add_table(
        doc,
        "表3-5 开发与运行环境",
        ["项目", "版本 / 配置"],
        [
            ["操作系统", "Windows 11（PowerShell 7）"],
            ["Node.js / npm", "Node.js 24.20.0 / npm 11.19.0"],
            ["Python", "Python 3.12.14；使用项目内 .venv 虚拟环境"],
            ["数据库", "MySQL 8.1.0，数据库 qingchuan_mall，字符集 utf8mb4"],
            ["浏览器 / 测试", "Chrome 159；pytest 8.3.5；可选浏览器端到端走查"],
            ["服务端口", "Flask 5000；顾客商城 5173；管理后台 5174"],
            ["前端构建", "Vite 7.3.8；npm run build 生成 dist/"],
        ],
        widths=[4.2, 11.4],
    )


# ---------------------------------------------------------------------------
# Chapter 4
# ---------------------------------------------------------------------------

def add_chapter4(doc):
    h1(doc, "第4章 数据库设计")

    h2(doc, "4.1 概念结构设计")
    body(
        doc,
        "根据需求分析，系统识别出管理员、会员、分类、商品、购物车项、订单和订单明细七个核心实体。会员与订单是"
        "一对多关系；订单与订单明细是一对多关系；商品与订单明细是一对多关系，但订单明细保存商品名称、图片、价格等"
        "快照，商品被删除后外键置空而记录仍然保留；会员与商品之间通过购物车项形成多对多关系，并记录数量。",
    )
    body(
        doc,
        "分类采用自关联的父子关系：pid 为 0 表示一级分类，其余表示其上级一级分类的编号。系统限制分类最多两级，"
        "商品只能归属于二级分类。ER 图如图 4-1 所示，图中列出各实体的主要字段，PK 表示主键，FK 表示外键。",
    )
    add_figure(doc, DIAGRAMS / "er-diagram.png", "图4-1 数据库 ER 图（核心实体与主要字段）", width_cm=15.5)

    h2(doc, "4.2 逻辑结构设计")
    body(
        doc,
        "在概念模型基础上，将实体映射为 7 张 InnoDB 表，字符集统一为 utf8mb4，排序规则为 utf8mb4_unicode_ci。"
        "所有表使用自增整数主键，金额字段使用 DECIMAL(10,2)，时间字段使用 DATETIME 并设置默认当前时间。各表结构"
        "如下。",
    )
    add_table(
        doc,
        "表4-1 管理员表（admins）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["username", "VARCHAR(32)", "非空，唯一，管理员登录名"],
            ["password_hash", "VARCHAR(255)", "非空，Werkzeug scrypt 密码哈希"],
            ["avatar", "VARCHAR(255)", "头像路径，默认空字符串"],
            ["last_login_at", "DATETIME", "最近登录时间，可为空"],
            ["last_login_ip", "VARCHAR(64)", "最近登录 IP，可为空"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间，默认当前时间"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-2 会员表（users）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["username", "VARCHAR(32)", "非空，唯一"],
            ["password_hash", "VARCHAR(255)", "非空，密码哈希"],
            ["nickname", "VARCHAR(32)", "昵称，默认空字符串，界面为空时回退显示用户名"],
            ["phone", "VARCHAR(20)", "手机号，可空字符串"],
            ["avatar", "VARCHAR(255)", "头像路径"],
            ["status", "TINYINT", "1 正常，0 禁用；禁用后旧令牌失效"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-3 商品分类表（categories）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["name", "VARCHAR(40)", "非空，分类名称；同一父级下不可重名"],
            ["pid", "INT", "非空，默认 0；0 为一级分类，否则为上级分类 ID"],
            ["picture", "VARCHAR(255)", "分类图片路径"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-4 商品表（products）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["name", "VARCHAR(100)", "非空，商品名称"],
            ["subtitle", "VARCHAR(160)", "副标题 / 卖点，默认空字符串"],
            ["category_id", "INT", "非空，外键 → categories.id，ON DELETE RESTRICT"],
            ["price", "DECIMAL(10,2)", "非空，销售价，必须大于 0"],
            ["original_price", "DECIMAL(10,2)", "划线价，可空；非空时不得低于销售价"],
            ["stock / sales", "INT", "库存 / 销量，默认 0"],
            ["picture / album", "VARCHAR(255) / JSON", "主图路径与相册数组（最多 6 张）"],
            ["spec / description", "VARCHAR(120) / TEXT", "规格与详情文本"],
            ["on_sale", "TINYINT(1)", "上架状态，默认 1；下架后前台隐藏"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-5 购物车表（cart_items）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["user_id", "INT", "外键 → users.id，ON DELETE CASCADE"],
            ["product_id", "INT", "外键 → products.id，ON DELETE CASCADE"],
            ["quantity", "INT", "购买数量，默认 1；接口限制 1~999 且不超过库存"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间"],
            ["唯一约束", "—", "uq_cart_user_product(user_id, product_id)"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-6 订单表（orders）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["order_no", "VARCHAR(32)", "非空，唯一；由 QC + 时间戳 + 随机数生成"],
            ["user_id", "INT", "外键 → users.id，ON DELETE RESTRICT"],
            ["total_amount", "DECIMAL(10,2)", "订单总额，由后端按商品价格计算"],
            ["status", "VARCHAR(24)", "pending_payment / pending_shipping / pending_receipt / completed / cancelled"],
            ["receiver_name / receiver_phone / receiver_address / remark", "VARCHAR", "收货信息与备注"],
            ["payment_time / shipping_time / complete_time / cancel_time", "DATETIME", "各阶段时间，可为空"],
            ["created_at / updated_at", "DATETIME", "创建时间 / 更新时间"],
        ],
        widths=[3.8, 4.0, 7.8],
    )
    add_table(
        doc,
        "表4-7 订单明细表（order_items）",
        ["字段名", "类型", "约束与说明"],
        [
            ["id", "INT", "主键，自增"],
            ["order_id", "INT", "外键 → orders.id，ON DELETE CASCADE"],
            ["product_id", "INT", "外键 → products.id，ON DELETE SET NULL，可为空"],
            ["product_name / product_picture / spec", "VARCHAR", "下单时的商品快照"],
            ["price / quantity / subtotal", "DECIMAL / INT / DECIMAL", "成交单价、数量与小计"],
        ],
        widths=[3.8, 4.0, 7.8],
    )

    h2(doc, "4.3 关键约束与索引设计")
    body(doc, "数据库约束与索引设计主要考虑以下方面：")
    bullet(doc, "用户表 username、管理员表 username、订单表 order_no 建立唯一索引；购物车对 (user_id, product_id) 建立唯一约束，避免同一商品重复成行。", "唯一性约束：")
    bullet(doc, "products.category_id、cart_items.user_id / product_id、orders.user_id、order_items.order_id / product_id 建立外键。分类删除使用 RESTRICT，防止误删仍有商品的分类；商品删除时购物车级联清理、订单明细的 product_id 置空。", "外键与删除策略：")
    bullet(doc, "购物车按 user_id 查询、订单按 user_id / status / created_at 查询、商品按 category_id / on_sale 查询，因此分别为对应列建立普通索引。", "查询索引：")
    bullet(doc, "订单状态与时间字段使用可读字符串和 DATETIME，方便后台筛选和展示；商品相册使用 JSON 保存字符串数组，前端序列化为缩略图列表。", "字段类型：")
    bullet(doc, "下单时对购物车项和商品行执行 SELECT ... FOR UPDATE，在事务内完成校验、扣减库存与写入订单；任何一步异常都会回滚，避免出现“订单已建但库存未扣”或相反的情况。", "并发一致性：")
    body(
        doc,
        "商品快照是订单设计中的一个重要细节。如果订单明细直接依赖商品表实时数据，一旦商品改价或删除，历史订单的"
        "金额与名称就会变化甚至无法显示。因此，系统在 order_items 中冗余保存商品名、图片、规格、成交价，并允许"
        "product_id 在商品删除后置空，从而兼顾数据一致性和历史可追溯性。",
    )

    h2(doc, "4.4 演示数据设计")
    body(
        doc,
        "数据库初始化脚本 database/init.sql 在创建表结构后写入演示数据，数据规模如表 4-8 所示。订单日期使用 "
        "DATE_SUB(NOW(), INTERVAL n MONTH) 等表达式按导入时刻动态生成，因此无论在哪一天导入，后台“近 12 个月”"
        "图表都会有数据，而不必手工修改年月。",
    )
    add_table(
        doc,
        "表4-8 演示数据规模",
        ["数据表 / 项目", "数量", "说明"],
        [
            ["admins", "1", "后台管理员账号（密码哈希由初始化脚本写入）"],
            ["users", "2", "会员账号（用于关联演示订单）"],
            ["categories", "17", "5 个一级分类 + 12 个二级分类"],
            ["products", "18", "覆盖 5 个一级分类，图片存于 backend/uploads"],
            ["orders", "9", "覆盖待支付、待发货、待收货、已完成、已取消 5 种状态"],
            ["order_items", "18", "对应 9 笔订单，保存商品快照"],
            ["cart_items", "0", "演示数据不含购物车项，由顾客登录后添加"],
        ],
        widths=[3.8, 1.9, 9.9],
        center_cols=[1],
    )
    body(
        doc,
        "初始化数据包含 1 个管理员和 2 个会员，分别关联了不同状态的订单，便于从顾客端和管理员端同时观察业务。"
        "登录凭据不在仓库、界面或文档中公开，由项目维护者单独提供；密码以 scrypt 哈希保存，初始化脚本不包含"
        "明文密码。初始化脚本是可重复执行的：每次运行都会删除并重建设表，但会清空已有业务数据，因此 README 与"
        "脚本中都给出了明确的警告。",
    )


# ---------------------------------------------------------------------------
# Chapter 5
# ---------------------------------------------------------------------------

def add_chapter5(doc):
    h1(doc, "第5章 系统详细实现")

    h2(doc, "5.1 后端核心实现")
    body(
        doc,
        "后端使用 Flask[3] 应用工厂模式。create_app() 负责加载配置、初始化数据库与跨域、注册蓝图、设置上传目录、"
        "配置静态文件路由和统一异常处理。蓝图划分为 public、auth、cart、orders、admin_auth、admin_catalog 和 "
        "admin_manage，分别对应公开目录、会员认证、购物车、订单、管理员认证、后台目录与后台运营接口。",
    )
    body(
        doc,
        "每个路由函数只处理参数读取、调用校验 / 服务和返回统一结构；较复杂的订单事务放在 services.py 中。"
        "所有业务异常通过自定义 ApiError 抛出，由应用级错误处理器转换为 {errno, errmsg, data} 响应；未捕获异常"
        "会触发数据库回滚、写入日志并返回统一错误。",
    )
    body(
        doc,
        "鉴权方面，登录成功后使用 PyJWT 以 HS256 签发令牌，载荷包含 sub、role、iat 和 exp；auth_required() "
        "从 Authorization: Bearer 头（或兼容的 jwt 头）中取出令牌，校验签名与过期时间，并检查角色和账号状态。"
        "若令牌无效、过期、身份不匹配或会员被禁用，则返回 errno=2，由前端跳转登录。",
    )
    body(
        doc,
        "订单元数据与图片存储均依赖 MySQL[6] 与本地文件系统。订单是本项目业务逻辑的核心。购物车下单时，服务函数首先以行锁读取当前会员的购物车项和对应商品，逐项校验"
        "上架状态与库存，计算总价，再生成订单号、写入订单和订单明细并扣减库存；支付成功后更新订单状态和支付时间，"
        "同时按明细数量累计销量；取消仅允许待支付订单，取消时把库存返还。立即购买使用独立的直接下单函数，不经过"
        "也不清空购物车。代码 5-1 给出了下单事务的简化节选。",
    )
    add_code(
        doc,
        "代码5-1 下单事务核心流程（节选）",
        [
            "# backend/app/services.py（节选，省略参数校验与异常处理）",
            "cart_items = db.session.execute(",
            "    select(CartItem).where(CartItem.user_id == user_id).with_for_update()",
            ").scalars().all()",
            "products = db.session.execute(",
            "    select(Product).where(Product.id.in_(product_ids)).with_for_update()",
            ").scalars().all()",
            "order = Order(order_no=_new_order_no(), total_amount=total,",
            "              status='pending_payment', receiver_name=receiver_name, ...)",
            "db.session.add(order)",
            "db.session.flush()",
            "for cart_item in cart_items:",
            "    product = product_map[cart_item.product_id]",
            "    db.session.add(OrderItem(order_id=order.id, product_id=product.id,",
            "        product_name=product.name, price=product.price, quantity=cart_item.quantity, ...))",
            "    product.stock -= cart_item.quantity",
            "    db.session.delete(cart_item)",
            "db.session.commit()",
        ],
    )
    add_figure(doc, DIAGRAMS / "order-state.png", "图5-1 订单状态流转图", width_cm=15.5)
    body(
        doc,
        "图片上传使用统一的 save_upload() 工具：校验 filename 与扩展名，限制 5MB，使用 UUID 作为新文件名，并按 "
        "product / category / avatar 等类型保存到 backend/uploads 的对应子目录。静态路由 /uploads/<path> 读取文件。"
        "订单创建后再支付时，商品销量才会变化；待支付订单取消后，库存返还而销量不变，从而避免未支付订单污染销量"
        "统计。",
    )
    body(
        doc,
        "仪表盘接口按当前日期向上取 12 个月，以订单创建时间分月统计订单数，以已支付状态（待发货、待收货、已完成）"
        "的订单金额分月累计销售额；累计销售额单独聚合所有已支付订单。最近订单查询使用预加载关联明细与会员，避免"
        "N+1 查询。",
    )

    h2(doc, "5.2 顾客商城实现")
    body(
        doc,
        "顾客商城采用 Vite + Vue 3 + Element Plus 实现。路由使用懒加载，访问需要登录的页面（购物车、结算、订单、"
        "个人中心）时，前置守卫会在没有令牌的情况下跳转登录页并携带 redirect 参数；登录成功后跳回原页面。",
    )
    body(
        doc,
        "状态管理基于 Pinia[10]：user store 保存令牌和用户信息并手动同步到 localStorage，cart store 保存购物车项、汇总和"
        "加载状态。Axios 请求拦截器自动注入 Authorization 头；响应拦截器根据 errno 显示 Element Plus 消息，遇到 2 "
        "时清理用户状态并跳转登录。这样，页面组件只需处理成功分支，失败分支由拦截器统一提示。",
    )
    body(
        doc,
        "首页调用 /api/home 获取分类树、热门商品与新品；商品列表将分类、关键词、排序和分页保存在 URL 查询参数中，"
        "既便于刷新后保持状态，也能通过链接直接分享筛选结果。商品详情页展示主图、相册、价格、规格、库存与同类"
        "推荐，并在登录后才能加入购物车或立即购买；未登录用户会被引导到登录页。",
    )
    add_figure(doc, SHOTS / "storefront-home.png", "图5-2 顾客商城首页", width_cm=14.6)
    add_figure(doc, SHOTS / "storefront-product-detail.png", "图5-3 商品详情页", width_cm=14.6)
    body(
        doc,
        "购物车页面按购物车项展示商品、单价、数量和小计，数量变化时同步请求后端并刷新徽标与合计；存在下架或库存"
        "不足的项时，页面会给出提示并禁用“去结算”。结算页可以选择从购物车结算或直接购买：前者由购物车接口返回"
        "当前项，后者通过 buy_now 参数把商品与数量带入后端，二者共用同一收货信息表单，提交成功后进入订单详情页"
        "继续模拟支付。",
    )
    add_figure(doc, SHOTS / "storefront-cart.png", "图5-4 购物车页面", width_cm=14.6)
    body(
        doc,
        "订单模块提供“全部 / 待支付 / 待发货 / 待收货 / 已完成 / 已取消”六个状态标签和分页列表；订单详情以步骤条"
        "展示提交、支付、发货、收货四个节点，只有当前状态允许的操作才会出现在状态栏。个人中心将资料修改、头像"
        "上传、密码修改和订单数量概览整合在同一页面，满足参考工程中个人中心功能点的同时增强了可用性。",
    )

    h2(doc, "5.3 管理后台实现")
    body(
        doc,
        "管理后台沿用参考项目的顶部栏 + 侧边菜单 + 内容区结构，并在视觉上统一为墨绿色品牌风格。侧边菜单使用 "
        "Element Plus 的 el-menu 路由模式，当前路由与高亮项自动对应；窄屏时侧边栏隐藏在抽屉中，由顶部按钮打开。"
        "顶部栏显示当前页面标题、前台商城入口和管理员下拉菜单。",
    )
    body(
        doc,
        "数据概览页从 /api/admin/dashboard 获取一次数据，渲染 5 个指标卡、两张 ECharts[9] 图表和最近订单表格。图表使用"
        "近 12 个月的真实月份、销售额和订单数，并按窗口大小自适应；销售额折线使用渐变面积填充，订单数使用柱状图，"
        "与参考工程的图表类型保持一致，但数据不再写死。",
    )
    add_figure(doc, SHOTS / "admin-dashboard.png", "图5-5 管理后台数据概览", width_cm=14.6)
    body(
        doc,
        "分类管理使用树形表格展示两级分类，数据从后端平铺列表转换为 children 结构后交给 el-table 的树形模式。"
        "新增和编辑共用 CategoryEdit 组件，支持分类图片上传、二级分类开关与上级分类选择；删除前前端会提示存在子"
        "分类的情况，后端还会进一步检查商品数量。",
    )
    add_figure(doc, SHOTS / "admin-category.png", "图5-6 分类管理页面", width_cm=14.6)
    body(
        doc,
        "商品管理页面提供关键词、分类、上下架状态筛选和分页；表格展示主图、分类、价格、库存、销量和状态开关。"
        "点击新增或编辑会打开 GoodsEdit 组件，表单包含名称、副标题、分组分类下拉、销售价、划线价、库存、规格、"
        "主图、最多 6 张相册图、详情文本和上架状态。图片上传组件与商品编辑组件分别封装了上传成功 / 失败处理与"
        "表单校验，表单提交后页面自动刷新列表。",
    )
    add_figure(doc, SHOTS / "admin-goods.png", "图5-7 商品管理页面", width_cm=14.6)
    body(
        doc,
        "订单管理支持按订单号、收货人或会员搜索，按状态筛选，并分页展示。表格操作列根据订单状态显示“查看”"
        "“发货”“取消订单”等按钮；订单详情弹窗展示会员、收货信息、商品明细和金额，发货或取消后同时刷新列表与"
        "详情。会员管理支持搜索、查看订单数和累计消费，并通过开关启用或禁用账号；个人中心支持头像上传、密码"
        "修改和登录信息展示。",
    )
    add_figure(doc, SHOTS / "admin-orders.png", "图5-8 管理后台订单管理页面", width_cm=14.6)

    h2(doc, "5.4 关键问题与解决")
    bullet(
        doc,
        "参考压缩包中的分类页和商品页是占位内容，缺少可用的后端接口。解决办法是完整设计 Flask API 与基于 Vue 3 "
        "组合式 API 的数据流，补全分类、商品、购物车、订单等页面和组件，并让前端通过真实接口获取数据。",
        "脚手架不完整：",
    )
    bullet(
        doc,
        "如果只在前端判断库存和金额，可能出现被篡改请求或并发超卖。系统将金额计算、库存判断与扣减全部放到后端"
        "事务中，通过行锁和回滚保证一致性，前端只负责展示与收集输入。",
        "库存与订单一致性：",
    )
    bullet(
        doc,
        "订单中的商品可能被后台修改价格或删除。通过在 order_items 中保存商品快照并设置外键 SET NULL，历史订单仍"
        "能显示原商品信息与成交价。",
        "历史订单可追溯：",
    )
    bullet(
        doc,
        "图片上传既要防止非法扩展名，也要限制体积并避免文件名冲突。后端使用扩展名白名单、5MB 限制和 UUID 文件名；"
        "前端在上传前做类型 / 大小检查，并在失败时给出明确提示。",
        "上传与文件安全：",
    )
    bullet(
        doc,
        "写作过程中发现浅色品牌标识在深色背景上看不清，以及后台销售额数字在五列卡片中溢出。前者通过为浅色品牌"
        "标识设置反色叶片与深色文字修复，后者通过调整指标卡列宽比例与字号修复，并用截图回归确认。",
        "界面细节：",
    )


# ---------------------------------------------------------------------------
# Chapter 6
# ---------------------------------------------------------------------------

def add_chapter6(doc):
    h1(doc, "第6章 系统测试")

    h2(doc, "6.1 测试环境与测试策略")
    add_table(
        doc,
        "表6-1 测试环境",
        ["项目", "配置 / 工具"],
        [
            ["操作系统", "Windows 11"],
            ["后端环境", "Python 3.12.14 虚拟环境；Flask 3.1.0；pytest 8.3.5；MySQL 8.1.0"],
            ["前端环境", "Node.js 24.20.0；Chrome 159；Vite 开发服务器"],
            ["测试数据", "由 database/init.sql 导入的演示数据"],
        ],
        widths=[3.4, 12.2],
    )
    body(
        doc,
        "测试分为三层：第一层是后端接口集成测试，使用 Flask test client 与真实 MySQL，覆盖公开接口、认证、购物车、"
        "订单状态流转、后台增删改查、会员禁用与文件上传；第二层是前端生产构建测试，确认两个 Vue 工程可以正常"
        "打包；第三层是浏览器端到端走查，在真实 Chrome 中完成从登录、加购、结算、支付到后台发货、确认收货的完整"
        "流程，并检查桌面端和移动端关键页面。",
    )

    h2(doc, "6.2 后端接口测试")
    body(
        doc,
        "接口测试文件为 backend/tests/test_api.py，执行命令与结果如下：",
    )
    add_code(
        doc,
        None,
        [
            "cd backend",
            ".venv\\Scripts\\python.exe -m pytest tests/test_api.py -q",
            "....                                                                     [100%]",
            "4 passed in 7.77s",
        ],
    )
    add_table(
        doc,
        "表6-2 后端接口测试用例",
        ["测试用例", "覆盖内容", "结果"],
        [
            ["test_public_catalog_and_auth_guards", "健康检查、首页、商品列表 / 搜索 / 分类筛选、商品详情、未登录与角色越权拦截、错误密码登录", "通过"],
            ["test_cart_and_order_lifecycle", "购物车累加与库存校验、下单扣库存、支付累计销量、角色越权、发货、确认收货、立即购买、取消返还库存、重复取消 / 支付拦截、订单汇总与筛选", "通过"],
            ["test_admin_catalog_and_member_management", "创建一级 / 二级分类、分类树删除约束、新增 / 查询 / 下架 / 编辑 / 删除商品、非二级分类拦截、会员搜索与禁用 / 启用、禁用后令牌失效", "通过"],
            ["test_admin_upload", "图片上传、上传文件静态访问、未知上传类型拦截", "通过"],
        ],
        widths=[5.1, 8.8, 1.6],
        center_cols=[2],
    )
    body(
        doc,
        "测试所需的管理员与会员账号均在运行期间使用随机密码创建，不依赖仓库中的固定凭据；临时管理员会在测试"
        "结束后删除。从断言内容看，测试不仅覆盖正常路径，也覆盖了若干容易遗漏的边界情况：库存不足时加入购物车、"
        "重复支付、取消后再支付、取消后再取消、删除带有子分类或商品的分类、会员禁用后的旧令牌访问、非二级分类挂"
        "商品等。这些用例能在后续修改代码时帮助快速发现回归问题。",
    )

    h2(doc, "6.3 浏览器端到端测试")
    body(
        doc,
        "浏览器测试在桌面端 1440×1000 和移动端 390×844 两种视口下进行，使用真实的 Chrome 页面点击、输入和弹出框"
        "确认，而不是直接调用接口绕过界面。测试步骤与结果如下：",
    )
    step(doc, 1, "打开顾客商城首页，检查分类入口、精选商品和图片加载；首页展示正常。")
    step(doc, 2, "使用会员账号登录（登录凭据由项目维护者单独提供）；登录成功跳回首页，购物车状态随之同步。")
    step(doc, 3, "打开“云感主动降噪耳机”详情，加入购物车；购物车徽标由 0 变为 1，购物车页展示正确商品与金额。")
    step(doc, 4, "在购物车点击数量“+”，数量和商品件数更新为 2，合计金额变为 798.00 元。")
    step(doc, 5, "去结算，填写收货地址并提交订单；跳转订单详情，状态为待支付，订单号、商品与金额正确。")
    step(doc, 6, "点击“立即支付（模拟）”，在确认框中确认；订单状态变为待发货，再次点击不会重复支付。")
    step(doc, 7, "使用管理员账号登录后台，查看仪表盘、分类、商品、会员与个人中心页面；图表与统计值正常显示。")
    step(doc, 8, "后台按新订单号搜索并发货，订单状态变为待收货；回到顾客端订单详情确认收货，状态变为已完成。")
    step(doc, 9, "验证订单列表状态筛选、分类筛选、搜索“耳机”（2 个结果）、注册新会员；功能均正常。")
    step(doc, 10, "切换到 390px 宽度，检查顾客商城首页、商品列表、商品详情和后台仪表盘 / 抽屉菜单；布局可用，无横向溢出导致的不可操作问题。")
    body(
        doc,
        "整个浏览器走查过程中，控制台未出现 JavaScript 异常、error 或 warning 日志，接口均返回预期结果；前端"
        "生产构建（npm run build）两个工程均成功。移动端首页效果如图 6-1 所示，可以看到头部搜索框换行、分类导航"
        "横向滚动、商品卡片改为两列等响应式适配。",
    )
    add_figure(doc, SHOTS / "storefront-mobile-home.png", "图6-1 移动端商城首页", width_cm=6.2)

    h2(doc, "6.4 缺陷修复与回归")
    add_table(
        doc,
        "表6-3 测试过程中发现并修复的问题",
        ["问题", "原因", "处理结果"],
        [
            ["参考工程的分类页、商品页为占位文本", "课程脚手架功能未完成", "实现完整页面、组件与接口，并通过接口测试与浏览器流程验证"],
            ["五列指标卡中的销售额显示被截断", "长金额与五列布局、字号不匹配", "扩大首列比例并调整字号，桌面端与移动端截图确认不再截断"],
            ["浅色品牌标识在深色背景上不可见", "叶片与背景使用了相同颜色", "为浅色标识增加反色叶片与文字样式，登录页、侧栏与页脚恢复可读"],
            ["商品管理测试中上传后文件被占用", "Windows 下响应对象尚未关闭便尝试删除测试文件", "在测试中显式关闭响应后清理临时文件，测试稳定通过"],
        ],
        widths=[3.8, 5.4, 6.4],
    )
    body(
        doc,
        "需要说明的是，测试过程中还遇到过 Windows 上 Vite 文件监听器因编辑器临时文件触发 EBUSY 的问题。该问题属于"
        "开发环境与编辑器写入方式的交互，并非业务代码缺陷；在 Vite 配置中添加对临时目录的忽略规则并保证演示时"
        "不频繁改写源码后，开发服务器可稳定运行。",
    )

    h2(doc, "6.5 测试结论")
    body(
        doc,
        "综合接口测试、前端构建和浏览器端到端走查，系统已实现第 2 章提出的主要功能需求，主要业务流程可以完整"
        "走通；库存、订单状态和权限校验在正常路径与异常路径下均表现正确；两套前端能够分别完成顾客购物与后台运营"
        "任务。测试也再次说明，把金额、库存、状态变更放在后端事务内处理，是保证电商系统数据一致性的关键。",
    )


# ---------------------------------------------------------------------------
# Chapter 7
# ---------------------------------------------------------------------------

def add_chapter7(doc):
    h1(doc, "第7章 总结与展望")

    h2(doc, "7.1 工作总结")
    body(
        doc,
        "本课程设计完成了一个可运行、可演示的电商系统。系统从前台商品浏览、购物车、结算、模拟支付，到后台分类、"
        "商品、订单、会员管理和数据统计，覆盖了电商业务的主要闭环。项目使用 Vue 3 与 Element Plus 构建了两个独立的"
        "前端应用，使用 Flask 与 SQLAlchemy 实现了 RESTful API，使用 MySQL 8 完成了 7 张业务表的设计与初始化脚本。",
    )
    body(
        doc,
        "在工程实现上，系统综合运用了组件化、路由守卫、状态持久化、Axios 拦截器、统一响应结构、JWT 鉴权、数据库"
        "事务与行级锁、外键约束、文件上传和 ECharts 数据可视化等知识。通过对参考脚手架的阅读和改造，也体会到"
        "“先理解结构、再补全业务”的重要性：保留合理的分层与交互方式，能够显著降低开发成本；而接口约定、统一的"
        "错误处理和可重复的演示数据，则是保证前后端协作与课堂演示顺利的基础。",
    )

    h2(doc, "7.2 不足与展望")
    body(doc, "由于课程设计时间和个人能力所限，系统仍有一些可以继续完善的地方：")
    bullet(doc, "模拟支付尚未对接真实的支付网关，也没有退款、对账和支付回调处理；后续可以接入支付沙箱完成真实支付流程。", "支付与交易：")
    bullet(doc, "发货仅记录状态与时间，没有运单号和物流轨迹；后续可以接入快递查询接口或增加物流时间线。", "物流与售后：")
    bullet(doc, "管理员目前是单角色，修改密码后旧 JWT 在过期前仍可能被服务端接受；后续可以加入令牌版本号或黑名单机制，并实现多角色权限管理。", "权限与安全：")
    bullet(doc, "商品未实现 SKU 多规格、优惠券、秒杀、评价、收藏和推荐；收货地址也只能在下单时手动填写，后续可扩展地址簿与默认地址。", "业务扩展：")
    bullet(doc, "当前图片校验仅基于扩展名与大小，生产环境可增加图片内容检测、对象存储和 CDN；CORS 也应收紧到具体域名。", "上传与部署：")
    bullet(doc, "前端使用了 Element Plus 的全量引入与图标全量注册，构建产物偏大；后续可以按需引入，并增加更细的自动化端到端测试和持续集成。", "性能与工程化：")
    body(
        doc,
        "总体而言，本次课程设计达到了巩固全栈开发知识、训练软件工程方法和积累项目经验的目标。后续如有更多时间，"
        "希望把真实支付、物流、权限和部署等能力逐步补充进来，使系统更接近可实际运营的电商平台。",
    )


# ---------------------------------------------------------------------------
# Back matter
# ---------------------------------------------------------------------------

def add_references(doc):
    h1(doc, "参考文献")
    references = [
        "[1] Vue.js. Vue.js 官方文档[EB/OL]. https://cn.vuejs.org/, 2026-12-15.",
        "[2] Element Plus. Element Plus 组件库文档[EB/OL]. https://element-plus.org/zh-CN/, 2026-12-15.",
        "[3] Pallets. Flask Documentation[EB/OL]. https://flask.palletsprojects.com/, 2026-12-15.",
        "[4] Pallets. Flask-SQLAlchemy Documentation[EB/OL]. https://flask-sqlalchemy.palletsprojects.com/, 2026-12-15.",
        "[5] SQLAlchemy. SQLAlchemy Documentation[EB/OL]. https://docs.sqlalchemy.org/, 2026-12-15.",
        "[6] Oracle. MySQL 8.0 Reference Manual[EB/OL]. https://dev.mysql.com/doc/refman/8.0/en/, 2026-12-15.",
        "[7] PyJWT. PyJWT Documentation[EB/OL]. https://pyjwt.readthedocs.io/, 2026-12-15.",
        "[8] Axios. Axios Documentation[EB/OL]. https://axios-http.com/docs/intro, 2026-12-15.",
        "[9] Apache ECharts. Apache ECharts Documentation[EB/OL]. https://echarts.apache.org/handbook/, 2026-12-15.",
        "[10] Pinia. Pinia Documentation[EB/OL]. https://pinia.vuejs.org/, 2026-12-15.",
        "[11] 课程提供.“前端.zip”“后台.zip”Vue 3 微商城脚手架[Z]. 2026.",
    ]
    for reference in references:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Pt(24)
        p.paragraph_format.first_line_indent = Pt(-24)
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(reference)
        set_run_font(run, size=10.5, color=BODY_GRAY)


def add_appendix(doc):
    h1(doc, "附录A 运行与初始化说明")
    body(
        doc,
        "本附录给出演示机上的最小初始化步骤，详细说明与常见问题见项目根目录 README.md。",
    )
    add_code(
        doc,
        "A-1 演示机初始化与启动命令（Windows PowerShell）",
        [
            "# 1. 准备后端环境变量（按本机 MySQL 修改）",
            "cd backend; Copy-Item .env.example .env",
            "# 2. 初始化数据库（会重建 qingchuan_mall 业务表与演示数据）",
            "powershell -ExecutionPolicy Bypass -File .\\scripts\\init-db.ps1",
            "# 3. 安装后端与前端依赖（首次使用）",
            ".venv\\Scripts\\python.exe -m pip install -r requirements.txt",
            "cd ..\\mall-web; npm install; cd ..\\mall-admin; npm install; cd ..",
            "# 4. 启动（也可以直接运行 scripts\\start-all.ps1）",
            "powershell -ExecutionPolicy Bypass -File .\\scripts\\start-all.ps1",
        ],
    )
    add_table(
        doc,
        "表A-1 默认访问地址与说明",
        ["项目", "地址 / 名称", "说明"],
        [
            ["顾客商城", "http://127.0.0.1:5173", "使用会员账号登录，凭据由项目维护者单独提供"],
            ["管理后台", "http://127.0.0.1:5174", "使用管理员账号登录，凭据由项目维护者单独提供"],
            ["Flask API", "http://127.0.0.1:5000/api/health", "健康检查返回 errno 0 表示服务与数据库正常"],
            ["数据库", "qingchuan_mall", "MySQL 8.x，账号密码配置在 backend/.env"],
        ],
        widths=[2.2, 6.2, 7.2],
    )
    body(
        doc,
        "提交或公开分享项目前，请将 backend/.env 中的真实数据库密码替换为示例值或删除该文件，并在仓库中保留 "
        ".env.example。报告中的系统截图均来自本机实际运行结果，截图时间：2026 年 12 月。",
    )


def build_content(page_map):
    doc = setup_document()
    add_cover(doc)
    doc.add_page_break()
    add_chinese_abstract(doc)
    doc.add_page_break()
    add_english_abstract(doc)
    doc.add_page_break()
    add_toc(doc, OUTLINE, page_map)
    doc.add_page_break()
    for chapter_function in (
        add_chapter1,
        add_chapter2,
        add_chapter3,
        add_chapter4,
        add_chapter5,
        add_chapter6,
        add_chapter7,
    ):
        chapter_function(doc)
        doc.add_page_break()
    add_references(doc)
    doc.add_page_break()
    add_appendix(doc)
    return doc
