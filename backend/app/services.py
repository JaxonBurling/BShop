from datetime import datetime
from decimal import Decimal
import secrets

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .extensions import db
from .models import CartItem, Order, OrderItem, Product
from .utils import ApiError, MONEY_QUANT


def load_order(order_id: int):
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items), selectinload(Order.user))
    )
    return db.session.execute(stmt).scalar_one_or_none()


def _locked_order(order_id: int, user_id: int | None = None):
    stmt = select(Order).where(Order.id == order_id)
    if user_id is not None:
        stmt = stmt.where(Order.user_id == user_id)
    order = db.session.execute(stmt.with_for_update()).scalar_one_or_none()
    if order is None:
        raise ApiError("订单不存在", errno=4)
    return order


def _new_order_no() -> str:
    for _ in range(10):
        candidate = "QC" + datetime.now().strftime("%Y%m%d%H%M%S") + f"{secrets.randbelow(10000):04d}"
        if not db.session.execute(select(Order.id).where(Order.order_no == candidate)).scalar_one_or_none():
            return candidate
    raise ApiError("订单号生成失败，请重试")


def create_order(user_id: int, receiver_name: str, receiver_phone: str, receiver_address: str, remark: str):
    """Create an order from every item in the user's cart, reserving stock."""
    try:
        cart_items = (
            db.session.execute(
                select(CartItem).where(CartItem.user_id == user_id).with_for_update()
            )
            .scalars()
            .all()
        )
        if not cart_items:
            raise ApiError("购物车为空，请先添加商品")

        product_ids = sorted({item.product_id for item in cart_items})
        products = (
            db.session.execute(
                select(Product).where(Product.id.in_(product_ids)).with_for_update()
            )
            .scalars()
            .all()
        )
        product_map = {product.id: product for product in products}

        total = Decimal("0.00")
        for cart_item in cart_items:
            product = product_map.get(cart_item.product_id)
            if not product or not product.on_sale:
                raise ApiError("购物车中存在已下架商品，请移除后重试")
            if cart_item.quantity > product.stock:
                raise ApiError(f"商品“{product.name}”库存不足，当前仅剩 {product.stock} 件")
            total += product.price * cart_item.quantity
        total = total.quantize(MONEY_QUANT)

        order = Order(
            order_no=_new_order_no(),
            user_id=user_id,
            total_amount=total,
            status="pending_payment",
            receiver_name=receiver_name,
            receiver_phone=receiver_phone,
            receiver_address=receiver_address,
            remark=remark,
        )
        db.session.add(order)
        db.session.flush()

        for cart_item in cart_items:
            product = product_map[cart_item.product_id]
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    product_picture=product.picture or "",
                    spec=product.spec or "",
                    price=product.price,
                    quantity=cart_item.quantity,
                    subtotal=(product.price * cart_item.quantity).quantize(MONEY_QUANT),
                )
            )
            product.stock -= cart_item.quantity
            db.session.delete(cart_item)

        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise


def create_direct_order(
    user_id: int,
    product_id: int,
    quantity: int,
    receiver_name: str,
    receiver_phone: str,
    receiver_address: str,
    remark: str,
):
    """Create an order for a single product without touching the shopping cart."""
    try:
        product = db.session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        ).scalar_one_or_none()
        if product is None:
            raise ApiError("商品不存在", errno=4)
        if not product.on_sale:
            raise ApiError("商品已下架")
        if quantity > product.stock:
            raise ApiError(f"商品“{product.name}”库存不足，当前仅剩 {product.stock} 件")

        total = (product.price * quantity).quantize(MONEY_QUANT)
        order = Order(
            order_no=_new_order_no(),
            user_id=user_id,
            total_amount=total,
            status="pending_payment",
            receiver_name=receiver_name,
            receiver_phone=receiver_phone,
            receiver_address=receiver_address,
            remark=remark,
        )
        db.session.add(order)
        db.session.flush()
        db.session.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_picture=product.picture or "",
                spec=product.spec or "",
                price=product.price,
                quantity=quantity,
                subtotal=total,
            )
        )
        product.stock -= quantity
        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise


def pay_order(user_id: int, order_id: int):
    """Simulate paying for an order and increase product sales atomically."""
    try:
        order = _locked_order(order_id, user_id)
        if order.status != "pending_payment":
            raise ApiError("当前订单状态不可支付")
        product_ids = sorted({item.product_id for item in order.items if item.product_id})
        products = (
            db.session.execute(
                select(Product).where(Product.id.in_(product_ids)).with_for_update()
            )
            .scalars()
            .all()
        )
        product_map = {product.id: product for product in products}
        for item in order.items:
            product = product_map.get(item.product_id)
            if product:
                product.sales += item.quantity
        order.status = "pending_shipping"
        order.payment_time = datetime.now()
        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise


def cancel_order(order_id: int, user_id: int | None = None):
    """Cancel an unpaid order and return its reserved stock."""
    try:
        order = _locked_order(order_id, user_id)
        if order.status != "pending_payment":
            raise ApiError("只有待支付订单可以取消；已支付订单请联系管理员")
        product_ids = sorted({item.product_id for item in order.items if item.product_id})
        products = (
            db.session.execute(
                select(Product).where(Product.id.in_(product_ids)).with_for_update()
            )
            .scalars()
            .all()
        )
        product_map = {product.id: product for product in products}
        for item in order.items:
            product = product_map.get(item.product_id)
            if product:
                product.stock += item.quantity
        order.status = "cancelled"
        order.cancel_time = datetime.now()
        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise


def confirm_order(user_id: int, order_id: int):
    try:
        order = _locked_order(order_id, user_id)
        if order.status != "pending_receipt":
            raise ApiError("只有待收货订单可以确认收货")
        order.status = "completed"
        order.complete_time = datetime.now()
        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise


def ship_order(order_id: int):
    try:
        order = _locked_order(order_id)
        if order.status != "pending_shipping":
            raise ApiError("只有待发货订单可以发货")
        order.status = "pending_receipt"
        order.shipping_time = datetime.now()
        db.session.commit()
        return load_order(order.id)
    except Exception:
        db.session.rollback()
        raise
