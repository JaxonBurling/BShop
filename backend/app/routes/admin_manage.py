from datetime import datetime
from decimal import Decimal

from flask import Blueprint, g, request
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import selectinload

from ..auth_helpers import auth_required
from ..extensions import db
from ..models import (
    ORDER_STATUS_LABELS,
    PAID_ORDER_STATUSES,
    Category,
    Order,
    Product,
    User,
)
from ..serializers import admin_public, order_dict, user_public, user_with_stats
from ..services import cancel_order, ship_order
from ..utils import ApiError, get_payload, ok, pagination_args, parse_int

bp = Blueprint("admin_manage", __name__, url_prefix="/api/admin")


def _last_months(count: int = 12):
    now = datetime.now()
    year, month = now.year, now.month
    months = []
    for _ in range(count):
        months.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    months.reverse()
    return months


@bp.get("/dashboard")
@auth_required("admin")
def dashboard():
    months = _last_months(12)
    labels = [f"{year}-{month:02d}" for year, month in months]
    start_date = datetime(months[0][0], months[0][1], 1)
    orders = (
        db.session.execute(select(Order).where(Order.created_at >= start_date)).scalars().all()
    )
    sales = {label: Decimal("0.00") for label in labels}
    order_counts = {label: 0 for label in labels}
    for order in orders:
        label = order.created_at.strftime("%Y-%m")
        if label not in sales:
            continue
        order_counts[label] += 1
        if order.status in PAID_ORDER_STATUSES:
            sales[label] += order.total_amount

    paid_total = db.session.scalar(
        select(func.coalesce(func.sum(Order.total_amount), 0)).where(
            Order.status.in_(PAID_ORDER_STATUSES)
        )
    )
    stats = {
        "product_count": db.session.scalar(select(func.count(Product.id))) or 0,
        "category_count": db.session.scalar(select(func.count(Category.id))) or 0,
        "user_count": db.session.scalar(select(func.count(User.id))) or 0,
        "order_count": db.session.scalar(select(func.count(Order.id))) or 0,
        "sales_amount": round(float(paid_total or 0), 2),
        "pending_shipping_count": db.session.scalar(
            select(func.count(Order.id)).where(Order.status == "pending_shipping")
        )
        or 0,
        "pending_payment_count": db.session.scalar(
            select(func.count(Order.id)).where(Order.status == "pending_payment")
        )
        or 0,
    }
    recent_orders = (
        db.session.execute(
            select(Order)
            .options(selectinload(Order.items), selectinload(Order.user))
            .order_by(Order.id.desc())
            .limit(6)
        )
        .scalars()
        .all()
    )
    return ok(
        {
            "admin": admin_public(g.current_user),
            "stats": stats,
            "chart": {
                "months": labels,
                "sales": [round(float(sales[label]), 2) for label in labels],
                "orders": [order_counts[label] for label in labels],
            },
            "recent_orders": [order_dict(order, include_user=True) for order in recent_orders],
        }
    )


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

@bp.get("/order/list")
@auth_required("admin")
def admin_order_list():
    page, pagesize = pagination_args()
    stmt = (
        select(Order)
        .join(User, Order.user_id == User.id)
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    status = (request.args.get("status") or "").strip()
    if status:
        if status not in ORDER_STATUS_LABELS:
            raise ApiError("订单状态参数不正确")
        stmt = stmt.where(Order.status == status)
    keyword = (request.args.get("keyword") or "").strip()[:50]
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                Order.order_no.like(like),
                Order.receiver_name.like(like),
                Order.receiver_phone.like(like),
                User.username.like(like),
                User.nickname.like(like),
            )
        )
    stmt = stmt.order_by(Order.id.desc())
    page_obj = db.paginate(stmt, page=page, per_page=pagesize, error_out=False)
    return ok(
        {
            "list": [order_dict(order, include_user=True) for order in page_obj.items],
            "total": page_obj.total,
            "page": page,
            "pagesize": pagesize,
        }
    )


@bp.get("/order")
@auth_required("admin")
def admin_order_detail():
    order_id = parse_int(request.args.get("id"), "订单编号", minimum=1)
    order = (
        db.session.execute(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items), selectinload(Order.user))
        )
        .scalars()
        .first()
    )
    if order is None:
        raise ApiError("订单不存在", errno=4)
    return ok(order_dict(order, include_user=True))


@bp.post("/order/ship")
@auth_required("admin")
def admin_order_ship():
    payload = get_payload()
    order_id = parse_int(payload.get("id"), "订单编号", minimum=1)
    try:
        order = ship_order(order_id)
    except ApiError as exc:
        if exc.errno == 4:
            raise ApiError("订单不存在", errno=4)
        raise
    return ok(order_dict(order, include_user=True), "订单已发货")


@bp.post("/order/cancel")
@auth_required("admin")
def admin_order_cancel():
    payload = get_payload()
    order_id = parse_int(payload.get("id"), "订单编号", minimum=1)
    order = cancel_order(order_id)
    return ok(order_dict(order, include_user=True), "订单已取消，库存已返还")


# ---------------------------------------------------------------------------
# Members
# ---------------------------------------------------------------------------

@bp.get("/user/list")
@auth_required("admin")
def admin_user_list():
    page, pagesize = pagination_args()
    stmt = select(User)
    keyword = (request.args.get("keyword") or "").strip()[:50]
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(User.username.like(like), User.nickname.like(like), User.phone.like(like))
        )
    stmt = stmt.order_by(User.id.desc())
    page_obj = db.paginate(stmt, page=page, per_page=pagesize, error_out=False)

    ids = [user.id for user in page_obj.items]
    stats_map = {}
    if ids:
        rows = db.session.execute(
            select(
                Order.user_id,
                func.count(Order.id),
                func.coalesce(
                    func.sum(
                        case((Order.status.in_(PAID_ORDER_STATUSES), Order.total_amount), else_=0)
                    ),
                    0,
                ),
            )
            .where(Order.user_id.in_(ids))
            .group_by(Order.user_id)
        ).all()
        stats_map = {user_id: (count, spent) for user_id, count, spent in rows}
    data = []
    for user in page_obj.items:
        order_count, total_spent = stats_map.get(user.id, (0, 0))
        data.append(user_with_stats(user, order_count, total_spent))
    return ok(
        {
            "list": data,
            "total": page_obj.total,
            "page": page,
            "pagesize": pagesize,
        }
    )


@bp.post("/user/status")
@auth_required("admin")
def admin_user_status():
    payload = get_payload()
    user_id = parse_int(payload.get("id"), "会员编号", minimum=1)
    status = parse_int(payload.get("status"), "会员状态", minimum=0, maximum=1)
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("会员不存在", errno=4)
    user.status = status
    db.session.commit()
    return ok(user_public(user), "会员已启用" if status == 1 else "会员已禁用")
