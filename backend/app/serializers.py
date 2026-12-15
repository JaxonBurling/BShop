from .models import ORDER_STATUS_LABELS, PAID_ORDER_STATUSES


def dt(value):
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else None


def money(value):
    return round(float(value), 2) if value is not None else None


def category_dict(category):
    return {
        "id": category.id,
        "name": category.name,
        "pid": category.pid,
        "picture": category.picture or "",
    }


def category_tree(categories):
    nodes = {}
    roots = []
    for category in sorted(categories, key=lambda item: item.id):
        node = category_dict(category)
        node["children"] = []
        nodes[category.id] = node
    for category in sorted(categories, key=lambda item: item.id):
        node = nodes[category.id]
        if category.pid == 0:
            roots.append(node)
        elif category.pid in nodes:
            nodes[category.pid]["children"].append(node)
    return roots


def product_card(product):
    return {
        "id": product.id,
        "name": product.name,
        "subtitle": product.subtitle or "",
        "category_id": product.category_id,
        "category_name": product.category.name if product.category else "",
        "price": money(product.price),
        "original_price": money(product.original_price),
        "stock": product.stock,
        "sales": product.sales,
        "picture": product.picture or "",
        "spec": product.spec or "",
    }


def product_detail(product):
    data = product_card(product)
    data["album"] = product.album or []
    data["description"] = product.description or ""
    data["on_sale"] = bool(product.on_sale)
    data["created_at"] = dt(product.created_at)
    return data


def product_admin(product):
    data = product_detail(product)
    data["updated_at"] = dt(product.updated_at)
    return data


def admin_public(admin):
    return {
        "id": admin.id,
        "username": admin.username,
        "avatar": admin.avatar or "",
        "last_login_at": dt(admin.last_login_at),
        "last_login_ip": admin.last_login_ip or "",
    }


def user_public(user):
    return {
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname or user.username,
        "phone": user.phone or "",
        "avatar": user.avatar or "",
        "status": user.status,
        "created_at": dt(user.created_at),
    }


def cart_item_dict(item):
    product = item.product
    available = bool(product and product.on_sale and product.stock >= item.quantity)
    return {
        "id": item.id,
        "quantity": item.quantity,
        "available": available,
        "stock": product.stock if product else 0,
        "on_sale": bool(product.on_sale) if product else False,
        "product": product_card(product) if product else None,
        "subtotal": money(product.price * item.quantity) if product else 0,
    }


def order_item_dict(item):
    return {
        "id": item.id,
        "product_id": item.product_id,
        "product_name": item.product_name,
        "product_picture": item.product_picture or "",
        "spec": item.spec or "",
        "price": money(item.price),
        "quantity": item.quantity,
        "subtotal": money(item.subtotal),
    }


def order_dict(order, include_user=False):
    items = [order_item_dict(item) for item in order.items]
    data = {
        "id": order.id,
        "order_no": order.order_no,
        "user_id": order.user_id,
        "total_amount": money(order.total_amount),
        "status": order.status,
        "status_text": ORDER_STATUS_LABELS.get(order.status, order.status),
        "paid": order.status in PAID_ORDER_STATUSES,
        "receiver_name": order.receiver_name,
        "receiver_phone": order.receiver_phone,
        "receiver_address": order.receiver_address,
        "remark": order.remark or "",
        "item_count": sum(item["quantity"] for item in items),
        "items": items,
        "created_at": dt(order.created_at),
        "payment_time": dt(order.payment_time),
        "shipping_time": dt(order.shipping_time),
        "complete_time": dt(order.complete_time),
        "cancel_time": dt(order.cancel_time),
    }
    if include_user and order.user:
        data["user"] = {
            "id": order.user.id,
            "username": order.user.username,
            "nickname": order.user.nickname or order.user.username,
            "phone": order.user.phone or "",
        }
    return data


def user_with_stats(user, order_count, total_spent):
    data = user_public(user)
    data["order_count"] = int(order_count or 0)
    data["total_spent"] = money(total_spent or 0)
    return data
