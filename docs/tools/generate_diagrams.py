"""Generate clean SVG diagrams for the course design report.

The SVGs are rendered to PNG with headless Chrome (see README in docs/tools).
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "'Microsoft YaHei', 'PingFang SC', 'Noto Sans SC', sans-serif"
INK = "#26332c"
MUTED = "#7d887f"
LINE = "#e2dbd0"
BRAND = "#1f5c4a"
BRAND_DEEP = "#143a30"
ACCENT = "#dd8a58"
CREAM = "#f7f3ea"


def text(x, y, content, size=18, fill=INK, weight=400, anchor="start", font=FONT, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>'
        f"{escape(content)}</text>"
    )


def rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=16, sw=1.5, extra=""):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
    )


def line(x1, y1, x2, y2, stroke=LINE, sw=1.5, dashed=False, extra=""):
    dash = 'stroke-dasharray="7 7"' if dashed else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
        f'stroke-width="{sw}" {dash} {extra}/>'
    )


def svg_document(width, height, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#8f9c94"/>
    </marker>
    <filter id="softShadow" x="-10%" y="-10%" width="120%" height="130%">
      <feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#1f2a24" flood-opacity="0.06"/>
    </filter>
  </defs>
  <rect width="{width}" height="{height}" fill="#ffffff"/>
{body}
</svg>
"""


def architecture():
    width, height = 1400, 760
    parts = []
    parts.append(text(30, 54, "晴川优品电商系统 · 总体架构", 28, INK, 700))
    parts.append(text(1370, 53, "Vue 3 双端 + Flask REST API + MySQL 8", 16, MUTED, 400, "end"))

    # Panels
    parts.append(rect(30, 100, 350, 590, "#f8f4ec", "#e8e1d6", 24, 1.5, 'filter="url(#softShadow)"'))
    parts.append(rect(470, 100, 480, 590, "#eef5f2", "#d5e4dd", 24, 1.5, 'filter="url(#softShadow)"'))
    parts.append(rect(1030, 100, 340, 590, "#f5f1e8", "#e4dccf", 24, 1.5, 'filter="url(#softShadow)"'))

    parts.append(text(55, 140, "浏览器端", 25, BRAND_DEEP, 700))
    parts.append(text(55, 164, "Vue 3 单页应用", 15, MUTED))
    parts.append(text(495, 140, "Flask REST API", 25, BRAND_DEEP, 700))
    parts.append(text(495, 164, "Python 3.12 · 端口 5000", 15, MUTED))
    parts.append(text(1055, 140, "数据层", 25, BRAND_DEEP, 700))
    parts.append(text(1055, 164, "MySQL 8.1 · 本地文件", 15, MUTED))

    # Storefront card
    parts.append(rect(55, 188, 300, 196, "#ffffff", "#e8e1d6", 16))
    parts.append(text(75, 221, "顾客商城  mall-web", 21, BRAND, 700))
    parts.append(text(75, 245, "http://127.0.0.1:5173", 14, MUTED, font="Consolas, 'Microsoft YaHei', monospace"))
    parts.append(line(75, 258, 335, 258, "#f0ebe1"))
    for index, item in enumerate(["首页 · 分类 · 搜索 · 商品详情", "购物车 · 结算 · 模拟支付", "我的订单 · 个人中心 · 会员注册", "Element Plus + Pinia + Vue Router"]):
        parts.append(text(75, 287 + index * 26, item, 15, "#4a564f"))

    # Admin card
    parts.append(rect(55, 402, 300, 190, "#ffffff", "#e8e1d6", 16))
    parts.append(text(75, 435, "管理后台  mall-admin", 21, "#a9643f", 700))
    parts.append(text(75, 459, "http://127.0.0.1:5174", 14, MUTED, font="Consolas, 'Microsoft YaHei', monospace"))
    parts.append(line(75, 472, 335, 472, "#f0ebe1"))
    for index, item in enumerate(["数据概览 · ECharts 图表", "分类树 · 商品 · 订单 · 会员", "图片上传 · 个人中心", "Element Plus + ECharts"]):
        parts.append(text(75, 501 + index * 25, item, 15, "#4a564f"))

    parts.append(text(55, 636, "开发环境由 Vite 代理 /api、/uploads 到 Flask；", 14, MUTED))
    parts.append(text(55, 660, "生产构建可通过 VITE_API_BASE 指定接口地址。", 14, MUTED))

    # Middle boxes
    parts.append(rect(495, 186, 430, 42, "#ffffff", "#d7e5e1", 12))
    parts.append(text(512, 214, "接口约定：统一的 { errno, errmsg, data } JSON 结构", 15, BRAND_DEEP, 500))

    parts.append(rect(495, 250, 195, 108, "#ffffff", "#d7e5e1", 14))
    parts.append(text(515, 281, "JWT 鉴权", 19, BRAND, 700))
    parts.append(text(515, 307, "角色：user / admin", 15, "#526159"))
    parts.append(text(515, 332, "登录态校验、过期处理", 15, "#526159"))

    parts.append(rect(705, 250, 220, 108, "#ffffff", "#d7e5e1", 14))
    parts.append(text(725, 281, "业务接口", 19, BRAND, 700))
    parts.append(text(725, 307, "认证 · 商品 · 分类 · 购物车", 15, "#526159"))
    parts.append(text(725, 332, "订单 · 会员 · 统计", 15, "#526159"))

    parts.append(rect(495, 380, 430, 108, "#ffffff", "#d7e5e1", 14))
    parts.append(text(515, 411, "校验与订单事务", 19, BRAND, 700))
    parts.append(text(515, 437, "参数校验 · 角色校验 · 价格与库存校验", 15, "#526159"))
    parts.append(text(515, 462, "行级锁锁定库存 · 取消订单回补库存", 15, "#526159"))

    parts.append(rect(495, 512, 200, 108, "#ffffff", "#d7e5e1", 14))
    parts.append(text(515, 543, "SQLAlchemy ORM", 19, BRAND, 700))
    parts.append(text(515, 569, "模型映射与查询", 15, "#526159"))
    parts.append(text(515, 594, "PyMySQL 连接池", 15, "#526159"))

    parts.append(rect(715, 512, 210, 108, "#ffffff", "#d7e5e1", 14))
    parts.append(text(735, 543, "图片上传", 19, BRAND, 700))
    parts.append(text(735, 569, "类型 / 大小校验", 15, "#526159"))
    parts.append(text(735, 594, "随机文件名入库", 15, "#526159"))

    parts.append(text(495, 650, "错误处理：业务错误仍返回统一 JSON；", 14, MUTED))
    parts.append(text(495, 674, "未捕获异常统一回滚事务并记录日志。", 14, MUTED))

    # Right boxes
    parts.append(rect(1055, 186, 290, 254, "#ffffff", "#e4dccf", 16))
    parts.append(text(1075, 218, "MySQL 8.1", 20, BRAND_DEEP, 700))
    parts.append(text(1075, 242, "qingchuan_mall · InnoDB · utf8mb4", 13.5, MUTED))
    parts.append(line(1075, 254, 1325, 254, "#f0ebe1"))
    for index, item in enumerate(["admins / users", "categories / products", "cart_items", "orders / order_items"]):
        parts.append(text(1075, 283 + index * 27, item, 15, "#4a564f", font="Consolas, 'Microsoft YaHei', monospace"))
    parts.append(text(1075, 410, "演示机通过 database/init.sql 初始化", 14, MUTED))

    parts.append(rect(1055, 464, 290, 118, "#ffffff", "#e4dccf", 16))
    parts.append(text(1075, 496, "图片目录 backend/uploads", 18, BRAND, 700))
    for index, item in enumerate(["products / categories", "avatars / banners"]):
        parts.append(text(1075, 524 + index * 24, item, 15, "#4a564f", font="Consolas, 'Microsoft YaHei', monospace"))
    parts.append(text(1075, 569, "静态访问路径：/uploads/**", 14, MUTED))

    parts.append(text(1055, 630, "数据一致性与事务由数据库约束", 14, MUTED))
    parts.append(text(1055, 654, "与后端业务代码共同保证。", 14, MUTED))

    # Connectors
    parts.append(
        '<line x1="380" y1="300" x2="470" y2="300" stroke="#8f9c94" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>'
    )
    parts.append(text(425, 286, "HTTP / JSON", 13, MUTED, 500, "middle"))
    parts.append(
        '<line x1="380" y1="540" x2="470" y2="540" stroke="#8f9c94" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>'
    )
    parts.append(text(425, 526, "HTTP / JSON", 13, MUTED, 500, "middle"))

    parts.append(
        '<line x1="950" y1="300" x2="1030" y2="300" stroke="#8f9c94" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>'
    )
    parts.append(text(990, 286, "SQL", 14, MUTED, 500, "middle"))
    parts.append(
        '<line x1="950" y1="540" x2="1030" y2="540" stroke="#8f9c94" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>'
    )
    parts.append(text(990, 526, "文件读写", 14, MUTED, 500, "middle"))

    (OUT / "architecture.svg").write_text(svg_document(width, height, "\n".join(parts)), encoding="utf-8")


def entity(x, y, w, title, fields, color, clip_id):
    header_h = 44
    padding_top = 16
    row_h = 27
    h = header_h + padding_top + len(fields) * row_h + 16
    parts = [f'<clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" ry="16"/></clipPath>']
    parts.append(f'<g clip-path="url(#{clip_id})">')
    parts.append(rect(x, y, w, h, "#ffffff", "#dcd5ca", 16, 1.5))
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{header_h}" fill="{color}" stroke="none"/>')
    parts.append(text(x + 16, y + 29, title, 20, "#ffffff", 700, font="Consolas, 'Microsoft YaHei', monospace"))
    parts.append("</g>")
    parts.append(rect(x, y, w, h, "none", "#dcd5ca", 16, 1.5))
    for index, field in enumerate(fields):
        fy = y + header_h + padding_top + 13 + index * row_h
        marker = field[:3]
        if marker in ("PK ", "FK "):
            badge_color = ACCENT if marker == "PK " else BRAND
            parts.append(f'<rect x="{x + 14}" y="{fy - 13}" width="24" height="17" rx="5" fill="{badge_color}" opacity="0.12"/>')
            parts.append(text(x + 26, fy, marker.strip(), 11, badge_color, 700, "middle", "Consolas, monospace"))
            parts.append(text(x + 46, fy, field[3:], 16, "#3f4c44", 400, "start", "Consolas, 'Microsoft YaHei', monospace"))
        else:
            parts.append(text(x + 16, fy, field, 16, "#3f4c44", 400, "start", "Consolas, 'Microsoft YaHei', monospace"))
    return "\n".join(parts), h


def er_diagram():
    width, height = 1440, 840
    parts = []
    parts.append(text(40, 48, "晴川优品电商系统 · 数据库 ER 图", 26, INK, 700))
    parts.append(text(1400, 47, "核心实体与主要字段", 16, MUTED, 400, "end"))

    boxes = [
        (40, 80, 270, "users", ["PK id", "username", "password_hash", "nickname", "phone", "status"], BRAND),
        (380, 80, 280, "cart_items", ["PK id", "FK user_id", "FK product_id", "quantity"], "#3c7460"),
        (730, 80, 300, "products", ["PK id", "name", "FK category_id", "price", "stock", "sales", "on_sale"], "#2f6a55"),
        (1100, 80, 280, "categories", ["PK id", "name", "pid", "picture"], "#8a9a5b"),
        (40, 450, 300, "orders", ["PK id", "order_no", "FK user_id", "total_amount", "status", "receiver_name", "payment_time"], "#a9643f"),
        (380, 450, 300, "order_items", ["PK id", "FK order_id", "FK product_id", "product_name", "price", "quantity", "subtotal"], "#c58255"),
        (1100, 450, 270, "admins", ["PK id", "username", "password_hash", "avatar", "last_login_at"], "#74695e"),
    ]
    heights = {}
    for x, y, w, title, fields, color in boxes:
        markup, h = entity(x, y, w, title, fields, color, f"clip{title}")
        parts.append(markup)
        heights[title] = h

    # Relationship arrows
    arrow = 'stroke="#8f9c94" stroke-width="2" marker-start="url(#arrow)" marker-end="url(#arrow)"'
    parts.append(f'<line x1="310" y1="162" x2="380" y2="162" {arrow}/>')
    parts.append(text(345, 148, "1:N", 14, MUTED, 500, "middle"))
    parts.append(f'<line x1="730" y1="188" x2="660" y2="188" {arrow}/>')
    parts.append(text(695, 174, "1:N", 14, MUTED, 500, "middle"))
    parts.append(f'<line x1="1100" y1="150" x2="1030" y2="150" {arrow}/>')
    parts.append(text(1065, 136, "1:N", 14, MUTED, 500, "middle"))
    parts.append(f'<line x1="160" y1="318" x2="160" y2="450" {arrow}/>')
    parts.append(text(172, 386, "1:N", 14, MUTED, 500))
    parts.append(f'<line x1="340" y1="580" x2="380" y2="580" {arrow}/>')
    parts.append(text(360, 566, "1:N", 14, MUTED, 500, "middle"))

    # products -> order_items (nullable FK, snapshot keeps the order)
    parts.append(
        '<path d="M880 345 L880 392 L545 392 L545 450" fill="none" stroke="#8f9c94" stroke-width="2" '
        'stroke-dasharray="7 6" marker-end="url(#arrow)"/>'
    )
    parts.append(text(690, 380, "1:N（商品删除后置空，保留快照）", 14, MUTED))

    # Attribute notes
    parts.append(text(40, 780, "说明：", 15, BRAND_DEEP, 700))
    parts.append(text(88, 780, "PK = 主键，FK = 外键；categories.pid 自关联表示两级分类；", 15, MUTED))
    parts.append(text(88, 804, "完整字段类型、索引与约束见第 4 章及 database/init.sql。", 15, MUTED))

    (OUT / "er-diagram.svg").write_text(svg_document(width, height, "\n".join(parts)), encoding="utf-8")


def order_state_diagram():
    width, height = 1400, 330
    parts = []
    parts.append(text(30, 48, "订单状态流转", 26, INK, 700))
    parts.append(text(1370, 47, "模拟支付 · 可取消 · 库存回补", 15, MUTED, 400, "end"))

    nodes = [
        (80, "待支付", "pending_payment", "#fff4e8", "#d18a43", ""),
        (420, "待发货", "pending_shipping", "#eef5f1", "#1f5c4a", "支付成功后销量累计"),
        (760, "待收货", "pending_receipt", "#edf4f4", "#3c7f7c", "管理员确认发货"),
        (1100, "已完成", "completed", "#f2f3f1", "#66736b", "用户确认收货"),
    ]
    for x, label, code, fill, color, hint in nodes:
        parts.append(rect(x, 105, 220, 74, fill, color, 20, 1.6))
        parts.append(text(x + 110, 136, label, 22, color, 700, "middle"))
        parts.append(text(x + 110, 160, code, 13, color, 400, "middle", "Consolas, monospace"))
        if hint:
            parts.append(text(x + 110, 207, hint, 14, MUTED, 400, "middle"))

    steps = [(300, 142, "模拟支付"), (640, 142, "管理员发货"), (980, 142, "确认收货")]
    for x1, y1, label in steps:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x1 + 120}" y2="{y1}" stroke="#8f9c94" stroke-width="2" marker-end="url(#arrow)"/>')
        parts.append(text(x1 + 60, y1 - 14, label, 14, MUTED, 500, "middle"))

    # cancelled branch
    parts.append(rect(80, 245, 250, 58, "#f7f4ef", "#aca79c", 17, 1.5))
    parts.append(text(205, 271, "已取消  cancelled", 18, "#6f746d", 700, "middle"))
    parts.append(text(205, 293, "用户 / 管理员取消", 13, MUTED, 400, "middle"))
    parts.append('<line x1="190" y1="179" x2="190" y2="245" stroke="#8f9c94" stroke-width="2" marker-end="url(#arrow)"/>')
    parts.append(text(203, 221, "仅待支付", 13, MUTED, 500))
    parts.append(text(350, 280, "提交订单即预占库存；取消后自动返还", 14, MUTED))

    (OUT / "order-state.svg").write_text(svg_document(width, height, "\n".join(parts)), encoding="utf-8")


if __name__ == "__main__":
    architecture()
    er_diagram()
    order_state_diagram()
    print("diagrams written to", OUT)
