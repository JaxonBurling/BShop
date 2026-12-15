"""Integration tests for the Qingchuan Mall API.

Run from the backend directory after importing database/init.sql:
    .venv/Scripts/python.exe -m pytest tests/test_api.py -v

The tests use the seeded demo database and leave a few extra demo rows behind.
Re-import database/init.sql before recording a demonstration or packaging.
"""
import io
import os
import secrets
import uuid

import pytest

from app import create_app
from app.extensions import db
from app.models import Admin

RECEIVER = {
    "receiver_name": "接口测试",
    "receiver_phone": "13800009999",
    "receiver_address": "湖北省武汉市测试路1号测试小区",
    "remark": "pytest integration test",
}


@pytest.fixture(scope="session")
def app():
    return create_app()


@pytest.fixture(scope="session")
def client(app):
    return app.test_client()


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def random_password():
    return "Aa1!" + secrets.token_urlsafe(12)


@pytest.fixture(scope="session")
def admin_login(app):
    """Create a throwaway admin for the test run without storing credentials in the repo."""
    username = f"pytest_admin_{uuid.uuid4().hex[:8]}"
    password = random_password()
    with app.app_context():
        admin = Admin(username=username, avatar="")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        admin_id = admin.id
    yield username, password
    with app.app_context():
        admin = db.session.get(Admin, admin_id)
        if admin is not None:
            db.session.delete(admin)
            db.session.commit()


def admin_headers(client, admin_login):
    username, password = admin_login
    response = client.post("/api/admin/login", json={"username": username, "password": password})
    payload = response.get_json()
    assert payload["errno"] == 0, payload
    return auth(payload["data"]["token"])


def register_user(client, prefix="pytest"):
    username = f"{prefix}_{uuid.uuid4().hex[:8]}"
    password = random_password()
    response = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "password": password,
            "nickname": "测试会员",
            "phone": "13800001111",
        },
    )
    payload = response.get_json()
    assert payload["errno"] == 0, payload
    return username, password, payload["data"]["token"], payload["data"]["user"]


def public_product(client, product_id):
    response = client.get(f"/api/products/{product_id}")
    payload = response.get_json()
    assert payload["errno"] == 0, payload
    return payload["data"]


def test_public_catalog_and_auth_guards(client):
    health = client.get("/api/health").get_json()
    assert health["errno"] == 0

    home = client.get("/api/home").get_json()
    assert home["errno"] == 0
    assert len(home["data"]["categories"]) == 5
    assert len(home["data"]["hot_products"]) == 8
    assert home["data"]["categories"][0]["children"]

    products = client.get("/api/products", query_string={"page": 1, "pagesize": 9}).get_json()
    assert products["errno"] == 0
    assert products["data"]["total"] >= 18
    assert len(products["data"]["list"]) == 9

    search = client.get("/api/products", query_string={"keyword": "耳机"}).get_json()
    assert search["errno"] == 0
    assert search["data"]["total"] >= 2
    assert all("耳机" in (item["name"] + item["subtitle"] + item["spec"]) for item in search["data"]["list"])

    category = client.get("/api/products", query_string={"category_id": 1, "pagesize": 50}).get_json()
    assert category["errno"] == 0
    assert category["data"]["total"] >= 5

    detail = public_product(client, 1)
    assert detail["name"] == "云感主动降噪耳机"
    assert detail["category"]["name"] == "耳机音响"
    assert detail["category"]["parent"]["name"] == "数码影音"
    assert detail["stock"] >= 0

    missing = client.get("/api/products/999999").get_json()
    assert missing["errno"] == 4

    assert client.get("/api/cart").get_json()["errno"] == 2
    assert client.get("/api/admin/dashboard").get_json()["errno"] == 2

    username, password, token, _ = register_user(client, "public")
    assert client.post(
        "/api/auth/login", json={"username": username, "password": "wrong-password"}
    ).get_json()["errno"] == 1
    login = client.post(
        "/api/auth/login", json={"username": username, "password": password}
    ).get_json()
    assert login["errno"] == 0
    assert login["data"]["user"]["username"] == username
    assert client.get("/api/admin/dashboard", headers=auth(token)).get_json()["errno"] == 2


def test_cart_and_order_lifecycle(client, admin_login):
    username, password, user_token, _ = register_user(client, "order")
    headers = auth(user_token)

    before = public_product(client, 18)
    stock_before, sales_before = before["stock"], before["sales"]

    assert client.post(
        "/api/cart", json={"product_id": 18, "quantity": 1}, headers=headers
    ).get_json()["errno"] == 0
    second_add = client.post("/api/cart", json={"product_id": 18, "quantity": 1}, headers=headers).get_json()
    assert second_add["errno"] == 0

    cart = client.get("/api/cart", headers=headers).get_json()["data"]
    assert cart["summary"]["total_quantity"] == 2
    assert cart["summary"]["checkout_ready"] is True
    assert cart["summary"]["total_amount"] == pytest.approx(90.0)

    overstock = client.post(
        "/api/cart", json={"product_id": 18, "quantity": 9999}, headers=headers
    ).get_json()
    assert overstock["errno"] == 1

    order_response = client.post("/api/orders", json=RECEIVER, headers=headers).get_json()
    assert order_response["errno"] == 0, order_response
    order = order_response["data"]
    assert order["status"] == "pending_payment"
    assert order["item_count"] == 2
    assert order["total_amount"] == pytest.approx(90.0)

    assert client.get("/api/cart", headers=headers).get_json()["data"]["items"] == []
    after_order = public_product(client, 18)
    assert after_order["stock"] == stock_before - 2
    assert after_order["sales"] == sales_before

    empty_cart_order = client.post("/api/orders", json=RECEIVER, headers=headers).get_json()
    assert empty_cart_order["errno"] == 1

    paid = client.post(f"/api/orders/{order['id']}/pay", headers=headers).get_json()
    assert paid["errno"] == 0, paid
    assert paid["data"]["status"] == "pending_shipping"
    after_pay = public_product(client, 18)
    assert after_pay["stock"] == stock_before - 2
    assert after_pay["sales"] == sales_before + 2

    admin_token = admin_headers(client, admin_login)["Authorization"]
    admin_h = {"Authorization": admin_token}
    assert client.post(f"/api/admin/order/ship", json={"id": order["id"]}, headers=headers).get_json()["errno"] == 2
    shipped = client.post("/api/admin/order/ship", json={"id": order["id"]}, headers=admin_h).get_json()
    assert shipped["errno"] == 0, shipped
    assert shipped["data"]["status"] == "pending_receipt"

    confirmed = client.post(f"/api/orders/{order['id']}/confirm", headers=headers).get_json()
    assert confirmed["errno"] == 0
    assert confirmed["data"]["status"] == "completed"

    # Buy-now creates an order without touching the cart; cancelling returns stock.
    direct_before = public_product(client, 17)["stock"]
    direct = client.post(
        "/api/orders",
        json={**RECEIVER, "buy_now": {"product_id": 17, "quantity": 2}},
        headers=headers,
    ).get_json()
    assert direct["errno"] == 0, direct
    direct_order = direct["data"]
    assert direct_order["status"] == "pending_payment"
    assert direct_order["item_count"] == 2
    assert public_product(client, 17)["stock"] == direct_before - 2
    assert client.get("/api/cart", headers=headers).get_json()["data"]["items"] == []

    cancelled = client.post(f"/api/orders/{direct_order['id']}/cancel", headers=headers).get_json()
    assert cancelled["errno"] == 0
    assert cancelled["data"]["status"] == "cancelled"
    assert public_product(client, 17)["stock"] == direct_before
    assert client.post(f"/api/orders/{direct_order['id']}/cancel", headers=headers).get_json()["errno"] == 1
    assert client.post(f"/api/orders/{direct_order['id']}/pay", headers=headers).get_json()["errno"] == 1

    summary = client.get("/api/orders/summary", headers=headers).get_json()
    assert summary["errno"] == 0
    assert summary["data"]["completed"] == 1
    assert summary["data"]["cancelled"] == 1

    only_cancelled = client.get("/api/orders", query_string={"status": "cancelled"}, headers=headers).get_json()
    assert only_cancelled["data"]["total"] == 1
    assert client.get("/api/orders/999999", headers=headers).get_json()["errno"] == 4


def test_admin_catalog_and_member_management(client, admin_login):
    admin_h = admin_headers(client, admin_login)
    suffix = uuid.uuid4().hex[:6]

    top = client.post(
        "/api/admin/category/add",
        json={"name": f"测试一级{suffix}", "pid": 0, "picture": ""},
        headers=admin_h,
    ).get_json()
    assert top["errno"] == 0, top
    top_id = top["data"]["id"]

    child = client.post(
        "/api/admin/category/add",
        json={"name": f"测试二级{suffix}", "pid": top_id, "picture": ""},
        headers=admin_h,
    ).get_json()
    assert child["errno"] == 0, child
    child_id = child["data"]["id"]

    # A category with children cannot be deleted first.
    assert client.post("/api/admin/category/del", json={"id": top_id}, headers=admin_h).get_json()["errno"] == 1

    product = client.post(
        "/api/admin/goods/add",
        json={
            "name": "接口测试商品",
            "subtitle": "pytest",
            "category_id": child_id,
            "price": "12.34",
            "original_price": "20.00",
            "stock": 5,
            "spec": "测试规格",
            "picture": "",
            "album": [],
            "description": "第一段\n\n第二段",
            "on_sale": True,
        },
        headers=admin_h,
    ).get_json()
    assert product["errno"] == 0, product
    product_id = product["data"]["id"]

    found = client.get(
        "/api/admin/goods/list", query_string={"keyword": "接口测试商品"}, headers=admin_h
    ).get_json()
    assert found["errno"] == 0
    assert any(item["id"] == product_id for item in found["data"]["list"])

    # A category with products cannot be deleted.
    assert client.post("/api/admin/category/del", json={"id": child_id}, headers=admin_h).get_json()["errno"] == 1

    off = client.post(
        "/api/admin/goods/status", json={"id": product_id, "on_sale": False}, headers=admin_h
    ).get_json()
    assert off["errno"] == 0
    assert off["data"]["on_sale"] is False
    assert client.get(f"/api/products/{product_id}").get_json()["errno"] == 4
    assert client.get(
        "/api/products", query_string={"keyword": "接口测试商品"}
    ).get_json()["data"]["total"] == 0

    # A product can only belong to a second-level category.
    bad_category = client.post(
        "/api/admin/goods/add",
        json={
            "name": "分类层级测试",
            "category_id": top_id,
            "price": "1.00",
            "stock": 1,
            "picture": "",
            "album": [],
            "description": "x",
        },
        headers=admin_h,
    ).get_json()
    assert bad_category["errno"] == 1

    # Edit the product and make it visible again.
    edited = client.post(
        "/api/admin/goods/save",
        json={
            "id": product_id,
            "name": "接口测试商品-已修改",
            "subtitle": "pytest",
            "category_id": child_id,
            "price": "13.50",
            "original_price": "25.00",
            "stock": 7,
            "spec": "测试规格",
            "picture": "",
            "album": [],
            "description": "修改后的描述",
            "on_sale": True,
        },
        headers=admin_h,
    ).get_json()
    assert edited["errno"] == 0, edited
    assert edited["data"]["price"] == 13.5
    assert edited["data"]["stock"] == 7

    assert client.post("/api/admin/goods/del", json={"id": product_id}, headers=admin_h).get_json()["errno"] == 0
    assert client.post("/api/admin/category/del", json={"id": child_id}, headers=admin_h).get_json()["errno"] == 0
    assert client.post("/api/admin/category/del", json={"id": top_id}, headers=admin_h).get_json()["errno"] == 0

    # Member status changes also invalidate existing tokens.
    username, password, user_token, user = register_user(client, "member")
    listed = client.get(
        "/api/admin/user/list", query_string={"keyword": username}, headers=admin_h
    ).get_json()
    assert listed["errno"] == 0
    assert any(item["id"] == user["id"] for item in listed["data"]["list"])

    disabled = client.post(
        "/api/admin/user/status", json={"id": user["id"], "status": 0}, headers=admin_h
    ).get_json()
    assert disabled["errno"] == 0
    assert client.get("/api/me", headers=auth(user_token)).get_json()["errno"] == 2
    assert client.post(
        "/api/auth/login", json={"username": username, "password": password}
    ).get_json()["errno"] == 1

    enabled = client.post(
        "/api/admin/user/status", json={"id": user["id"], "status": 1}, headers=admin_h
    ).get_json()
    assert enabled["errno"] == 0
    assert client.post(
        "/api/auth/login", json={"username": username, "password": password}
    ).get_json()["errno"] == 0


def test_admin_upload(client, app, admin_login):
    admin_h = admin_headers(client, admin_login)
    one_pixel_png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    response = client.post(
        "/api/admin/upload/picture",
        data={
            "type": "product",
            "file": (io.BytesIO(one_pixel_png), "tiny-test.png"),
        },
        headers=admin_h,
        content_type="multipart/form-data",
    )
    payload = response.get_json()
    assert payload["errno"] == 0, payload
    path = payload["data"]["path"]
    assert path.startswith("/uploads/products/") and path.endswith(".png")

    served = client.get(path)
    assert served.status_code == 200
    assert served.data.startswith(b"\x89PNG")
    served.close()

    filename = path.rsplit("/", 1)[-1]
    saved_file = os.path.join(app.config["UPLOAD_FOLDER"], "products", filename)
    if os.path.exists(saved_file):
        os.remove(saved_file)

    bad_type = client.post(
        "/api/admin/upload/picture",
        data={"type": "unknown", "file": (io.BytesIO(one_pixel_png), "x.png")},
        headers=admin_h,
        content_type="multipart/form-data",
    ).get_json()
    assert bad_type["errno"] == 1
