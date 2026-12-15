import re

from flask import Blueprint, g, request
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from ..auth_helpers import auth_required
from ..extensions import db
from ..models import ORDER_STATUS_LABELS, Order
from ..serializers import order_dict
from ..services import (
    cancel_order,
    confirm_order,
    create_direct_order,
    create_order,
    pay_order,
)
from ..utils import (
    ApiError,
    get_payload,
    ok,
    optional_text,
    pagination_args,
    parse_int,
    required_text,
)

bp = Blueprint("orders", __name__, url_prefix="/api/orders")

PHONE_RE = re.compile(r"^[0-9+\- ]{6,20}$")


def _receiver_payload(payload: dict):
    receiver_name = required_text(payload, "receiver_name", "收货人", 30)
    receiver_phone = required_text(payload, "receiver_phone", "联系电话", 20)
    if not PHONE_RE.match(receiver_phone):
        raise ApiError("联系电话格式不正确")
    receiver_address = required_text(payload, "receiver_address", "收货地址", 255)
    if len(receiver_address) < 5:
        raise ApiError("请填写完整的收货地址")
    remark = optional_text(payload, "remark", 200)
    return receiver_name, receiver_phone, receiver_address, remark


@bp.post("")
@auth_required("user")
def submit_order():
    payload = get_payload()
    receiver_name, receiver_phone, receiver_address, remark = _receiver_payload(payload)
    buy_now = payload.get("buy_now")
    if buy_now is not None:
        if not isinstance(buy_now, dict):
            raise ApiError("立即购买参数格式不正确")
        product_id = parse_int(buy_now.get("product_id"), "商品编号", minimum=1)
        quantity = parse_int(buy_now.get("quantity"), "购买数量", minimum=1, maximum=999)
        order = create_direct_order(
            g.current_user.id,
            product_id,
            quantity,
            receiver_name,
            receiver_phone,
            receiver_address,
            remark,
        )
    else:
        order = create_order(
            g.current_user.id, receiver_name, receiver_phone, receiver_address, remark
        )
    return ok(order_dict(order), "订单提交成功，请尽快完成支付")


@bp.get("")
@auth_required("user")
def my_orders():
    page, pagesize = pagination_args()
    status = (request.args.get("status") or "").strip()
    stmt = (
        select(Order)
        .where(Order.user_id == g.current_user.id)
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    if status:
        if status not in ORDER_STATUS_LABELS:
            raise ApiError("订单状态参数不正确")
        stmt = stmt.where(Order.status == status)
    stmt = stmt.order_by(Order.created_at.desc(), Order.id.desc())
    page_obj = db.paginate(stmt, page=page, per_page=pagesize, error_out=False)
    return ok(
        {
            "list": [order_dict(order) for order in page_obj.items],
            "total": page_obj.total,
            "page": page,
            "pagesize": pagesize,
        }
    )


@bp.get("/summary")
@auth_required("user")
def my_order_summary():
    rows = db.session.execute(
        select(Order.status, func.count(Order.id))
        .where(Order.user_id == g.current_user.id)
        .group_by(Order.status)
    ).all()
    counts = {status: int(count) for status, count in rows}
    data = {status: counts.get(status, 0) for status in ORDER_STATUS_LABELS}
    data["total"] = sum(data.values())
    return ok(data)


def _owned_order(order_id: int):
    order = Order.query.filter_by(id=order_id, user_id=g.current_user.id).first()
    if order is None:
        raise ApiError("订单不存在", errno=4)
    return order


@bp.get("/<int:order_id>")
@auth_required("user")
def order_detail(order_id: int):
    return ok(order_dict(_owned_order(order_id)))


@bp.post("/<int:order_id>/pay")
@auth_required("user")
def pay(order_id: int):
    order = pay_order(g.current_user.id, order_id)
    return ok(order_dict(order), "支付成功")


@bp.post("/<int:order_id>/cancel")
@auth_required("user")
def cancel(order_id: int):
    order = cancel_order(order_id, g.current_user.id)
    return ok(order_dict(order), "订单已取消")


@bp.post("/<int:order_id>/confirm")
@auth_required("user")
def confirm(order_id: int):
    order = confirm_order(g.current_user.id, order_id)
    return ok(order_dict(order), "已确认收货")
