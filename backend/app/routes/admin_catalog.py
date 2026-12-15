from flask import Blueprint, request
from sqlalchemy import func, or_, select

from ..auth_helpers import auth_required
from ..extensions import db
from ..models import Category, Product
from ..serializers import category_dict, product_admin
from ..utils import (
    ApiError,
    clean_image_list,
    get_payload,
    local_image_path,
    ok,
    optional_text,
    pagination_args,
    parse_bool,
    parse_int,
    parse_money,
    required_text,
)

bp = Blueprint("admin_catalog", __name__, url_prefix="/api/admin")


# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------

@bp.get("/category/list")
@auth_required("admin")
def category_list():
    rows = db.session.execute(select(Category).order_by(Category.pid, Category.id)).scalars().all()
    return ok([category_dict(row) for row in rows])


@bp.get("/category")
@auth_required("admin")
def category_detail():
    category_id = parse_int(request.args.get("id"), "分类编号", minimum=1)
    category = db.session.get(Category, category_id)
    if category is None:
        raise ApiError("分类不存在", errno=4)
    return ok(category_dict(category))


def _check_duplicate_category(name: str, pid: int, exclude_id: int | None = None):
    stmt = select(Category.id).where(Category.name == name, Category.pid == pid)
    if exclude_id:
        stmt = stmt.where(Category.id != exclude_id)
    if db.session.execute(stmt.limit(1)).scalar_one_or_none():
        raise ApiError("同一级别下已存在同名分类")


@bp.post("/category/add")
@auth_required("admin")
def category_add():
    payload = get_payload()
    name = required_text(payload, "name", "分类名称", 40)
    pid = parse_int(payload.get("pid", 0), "上级分类", minimum=0)
    picture = local_image_path(payload.get("picture"), "分类图片")
    if pid != 0:
        parent = db.session.get(Category, pid)
        if parent is None:
            raise ApiError("上级分类不存在")
        if parent.pid != 0:
            raise ApiError("只支持两级分类，请选择一级分类作为上级")
    _check_duplicate_category(name, pid)
    category = Category(name=name, pid=pid, picture=picture)
    db.session.add(category)
    db.session.commit()
    return ok(category_dict(category), "分类新增成功")


@bp.post("/category/save")
@auth_required("admin")
def category_save():
    payload = get_payload()
    category_id = parse_int(payload.get("id"), "分类编号", minimum=1)
    category = db.session.get(Category, category_id)
    if category is None:
        raise ApiError("分类不存在", errno=4)
    name = required_text(payload, "name", "分类名称", 40)
    pid = parse_int(payload.get("pid", 0), "上级分类", minimum=0)
    picture = local_image_path(payload.get("picture"), "分类图片")

    if pid == category_id:
        raise ApiError("不能将自己设为上级分类")
    child_count = db.session.scalar(
        select(func.count(Category.id)).where(Category.pid == category.id)
    )
    if pid != 0:
        parent = db.session.get(Category, pid)
        if parent is None:
            raise ApiError("上级分类不存在")
        if parent.pid != 0:
            raise ApiError("只支持两级分类，请选择一级分类作为上级")
        if child_count:
            raise ApiError("该分类下存在二级分类，不能设为二级分类")
    elif category.products:
        raise ApiError("该分类下存在商品，不能设为一级分类")
    _check_duplicate_category(name, pid, category.id)

    category.name = name
    category.pid = pid
    category.picture = picture
    db.session.commit()
    return ok(category_dict(category), "分类修改成功")


@bp.post("/category/del")
@auth_required("admin")
def category_del():
    payload = get_payload()
    category_id = parse_int(payload.get("id"), "分类编号", minimum=1)
    category = db.session.get(Category, category_id)
    if category is None:
        raise ApiError("分类不存在", errno=4)
    if db.session.scalar(select(func.count(Category.id)).where(Category.pid == category.id)):
        raise ApiError("该分类下存在二级分类，请先删除二级分类")
    if db.session.scalar(select(func.count(Product.id)).where(Product.category_id == category.id)):
        raise ApiError("该分类下存在商品，请先移除或更换商品分类")
    db.session.delete(category)
    db.session.commit()
    return ok(True, "分类删除成功")


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

def _read_product_payload(payload: dict, existing: Product | None = None) -> dict:
    name = required_text(payload, "name", "商品名称", 100)
    subtitle = optional_text(payload, "subtitle", 160)
    category_id = parse_int(payload.get("category_id"), "商品分类", minimum=1)
    category = db.session.get(Category, category_id)
    if category is None:
        raise ApiError("商品分类不存在")
    if category.pid == 0:
        raise ApiError("商品只能选择二级分类")
    price = parse_money(payload.get("price"), "商品价格")
    original_price = parse_money(payload.get("original_price"), "划线价", allow_empty=True)
    if original_price is not None and original_price < price:
        raise ApiError("划线价不能低于销售价")
    stock = parse_int(payload.get("stock"), "商品库存", minimum=0, maximum=999999)
    picture = local_image_path(payload.get("picture"), "商品图片")
    album = clean_image_list(payload.get("album"))
    spec = optional_text(payload, "spec", 120)
    description = optional_text(payload, "description", 5000)
    default_on_sale = existing.on_sale if existing else True
    on_sale = parse_bool(payload["on_sale"], "上架状态") if "on_sale" in payload else default_on_sale
    return {
        "name": name,
        "subtitle": subtitle,
        "category_id": category_id,
        "price": price,
        "original_price": original_price,
        "stock": stock,
        "picture": picture,
        "album": album,
        "spec": spec,
        "description": description,
        "on_sale": on_sale,
    }


def _category_scope(category_id: int) -> list:
    category = db.session.get(Category, category_id)
    if category is None:
        return [-1]
    if category.pid == 0:
        child_ids = (
            db.session.execute(select(Category.id).where(Category.pid == category.id)).scalars().all()
        )
        return child_ids or [-1]
    return [category.id]


@bp.get("/goods/list")
@auth_required("admin")
def goods_list():
    page, pagesize = pagination_args()
    stmt = select(Product)
    keyword = (request.args.get("keyword") or "").strip()[:50]
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(Product.name.like(like), Product.subtitle.like(like), Product.spec.like(like))
        )
    raw_category_id = request.args.get("category_id")
    if raw_category_id not in (None, ""):
        category_id = parse_int(raw_category_id, "分类编号", minimum=1)
        stmt = stmt.where(Product.category_id.in_(_category_scope(category_id)))
    raw_status = request.args.get("on_sale")
    if raw_status not in (None, ""):
        stmt = stmt.where(Product.on_sale.is_(parse_bool(raw_status, "上架状态")))
    stmt = stmt.order_by(Product.id.desc())
    page_obj = db.paginate(stmt, page=page, per_page=pagesize, error_out=False)
    return ok(
        {
            "list": [product_admin(product) for product in page_obj.items],
            "total": page_obj.total,
            "page": page,
            "pagesize": pagesize,
        }
    )


@bp.get("/goods")
@auth_required("admin")
def goods_detail():
    product_id = parse_int(request.args.get("id"), "商品编号", minimum=1)
    product = db.session.get(Product, product_id)
    if product is None:
        raise ApiError("商品不存在", errno=4)
    return ok(product_admin(product))


@bp.post("/goods/add")
@auth_required("admin")
def goods_add():
    payload = get_payload()
    fields = _read_product_payload(payload)
    product = Product(**fields, sales=0)
    db.session.add(product)
    db.session.commit()
    return ok(product_admin(product), "商品新增成功")


@bp.post("/goods/save")
@auth_required("admin")
def goods_save():
    payload = get_payload()
    product_id = parse_int(payload.get("id"), "商品编号", minimum=1)
    product = db.session.get(Product, product_id)
    if product is None:
        raise ApiError("商品不存在", errno=4)
    fields = _read_product_payload(payload, existing=product)
    for key, value in fields.items():
        setattr(product, key, value)
    db.session.commit()
    return ok(product_admin(product), "商品修改成功")


@bp.post("/goods/status")
@auth_required("admin")
def goods_status():
    payload = get_payload()
    product_id = parse_int(payload.get("id"), "商品编号", minimum=1)
    on_sale = parse_bool(payload.get("on_sale"), "上架状态")
    product = db.session.get(Product, product_id)
    if product is None:
        raise ApiError("商品不存在", errno=4)
    product.on_sale = on_sale
    db.session.commit()
    return ok(product_admin(product), "商品已上架" if on_sale else "商品已下架")


@bp.post("/goods/del")
@auth_required("admin")
def goods_del():
    payload = get_payload()
    product_id = parse_int(payload.get("id"), "商品编号", minimum=1)
    product = db.session.get(Product, product_id)
    if product is None:
        raise ApiError("商品不存在", errno=4)
    db.session.delete(product)
    db.session.commit()
    return ok(True, "商品删除成功")
