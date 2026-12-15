from flask import Blueprint, g
from sqlalchemy import delete, select

from ..auth_helpers import auth_required
from ..extensions import db
from ..models import CartItem, Product
from ..serializers import cart_item_dict
from ..utils import ApiError, get_payload, ok, parse_int

bp = Blueprint("cart", __name__, url_prefix="/api/cart")


def _cart_payload(user_id: int):
    items = (
        db.session.execute(
            select(CartItem).where(CartItem.user_id == user_id).order_by(CartItem.id.desc())
        )
        .scalars()
        .all()
    )
    item_dicts = [cart_item_dict(item) for item in items]
    return {
        "items": item_dicts,
        "summary": {
            "total_quantity": sum(item["quantity"] for item in item_dicts),
            "total_amount": round(
                sum(item["subtotal"] for item in item_dicts if item["available"]), 2
            ),
            "checkout_ready": bool(item_dicts) and all(item["available"] for item in item_dicts),
            "item_count": len(item_dicts),
        },
    }


@bp.get("")
@auth_required("user")
def get_cart():
    return ok(_cart_payload(g.current_user.id))


@bp.post("")
@auth_required("user")
def add_to_cart():
    payload = get_payload()
    product_id = parse_int(payload.get("product_id"), "商品编号", minimum=1)
    quantity = parse_int(payload.get("quantity", 1), "购买数量", minimum=1, maximum=999)
    product = db.session.get(Product, product_id)
    if product is None:
        raise ApiError("商品不存在", errno=4)
    if not product.on_sale:
        raise ApiError("商品已下架")
    if product.stock <= 0:
        raise ApiError("商品已售罄")

    item = CartItem.query.filter_by(user_id=g.current_user.id, product_id=product.id).first()
    new_quantity = (item.quantity if item else 0) + quantity
    if new_quantity > product.stock:
        raise ApiError(f"库存不足，当前仅剩 {product.stock} 件")
    if item:
        item.quantity = new_quantity
    else:
        item = CartItem(user_id=g.current_user.id, product_id=product.id, quantity=quantity)
        db.session.add(item)
    db.session.commit()
    return ok(cart_item_dict(item), "已加入购物车")


@bp.put("/<int:item_id>")
@auth_required("user")
def update_cart_item(item_id: int):
    payload = get_payload()
    quantity = parse_int(payload.get("quantity"), "购买数量", minimum=1, maximum=999)
    item = CartItem.query.filter_by(id=item_id, user_id=g.current_user.id).first()
    if item is None:
        raise ApiError("购物车商品不存在", errno=4)
    product = item.product
    if product is None:
        raise ApiError("商品不存在", errno=4)
    if not product.on_sale:
        raise ApiError("商品已下架，请移除该商品")
    if quantity > product.stock:
        raise ApiError(f"库存不足，当前仅剩 {product.stock} 件")
    item.quantity = quantity
    db.session.commit()
    return ok(cart_item_dict(item))


@bp.delete("/<int:item_id>")
@auth_required("user")
def remove_cart_item(item_id: int):
    item = CartItem.query.filter_by(id=item_id, user_id=g.current_user.id).first()
    if item is None:
        raise ApiError("购物车商品不存在", errno=4)
    db.session.delete(item)
    db.session.commit()
    return ok(True, "已移除商品")


@bp.delete("")
@auth_required("user")
def clear_cart():
    db.session.execute(delete(CartItem).where(CartItem.user_id == g.current_user.id))
    db.session.commit()
    return ok(True, "购物车已清空")
