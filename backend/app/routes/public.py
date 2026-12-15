from flask import Blueprint, request
from sqlalchemy import or_, select, text

from ..extensions import db
from ..models import Category, Product
from ..serializers import category_tree, product_card, product_detail
from ..utils import ApiError, ok, pagination_args, parse_int

bp = Blueprint("public", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    db.session.execute(text("SELECT 1"))
    return ok({"service": "qingchuan-mall-api", "status": "up"})


@bp.get("/home")
def home():
    categories = db.session.execute(select(Category).order_by(Category.pid, Category.id)).scalars().all()
    hot_products = (
        db.session.execute(
            select(Product)
            .where(Product.on_sale.is_(True))
            .order_by(Product.sales.desc(), Product.id.desc())
            .limit(8)
        )
        .scalars()
        .all()
    )
    new_products = (
        db.session.execute(
            select(Product)
            .where(Product.on_sale.is_(True))
            .order_by(Product.id.desc())
            .limit(4)
        )
        .scalars()
        .all()
    )
    return ok(
        {
            "categories": category_tree(categories),
            "hot_products": [product_card(product) for product in hot_products],
            "new_products": [product_card(product) for product in new_products],
        }
    )


@bp.get("/categories")
def categories():
    rows = db.session.execute(select(Category).order_by(Category.pid, Category.id)).scalars().all()
    return ok(category_tree(rows))


@bp.get("/products")
def products():
    page, pagesize = pagination_args()
    stmt = select(Product).where(Product.on_sale.is_(True))

    keyword = (request.args.get("keyword") or "").strip()[:50]
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(
                Product.name.like(like),
                Product.subtitle.like(like),
                Product.spec.like(like),
            )
        )

    raw_category_id = request.args.get("category_id")
    if raw_category_id not in (None, ""):
        category_id = parse_int(raw_category_id, "分类编号")
        category = db.session.get(Category, category_id)
        if category is None:
            return ok({"list": [], "total": 0, "page": page, "pagesize": pagesize})
        if category.pid == 0:
            child_ids = (
                db.session.execute(select(Category.id).where(Category.pid == category.id)).scalars().all()
            )
            stmt = stmt.where(Product.category_id.in_(child_ids or [-1]))
        else:
            stmt = stmt.where(Product.category_id == category.id)

    sort = request.args.get("sort", "default")
    if sort == "price_asc":
        stmt = stmt.order_by(Product.price.asc(), Product.id.desc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Product.price.desc(), Product.id.desc())
    elif sort == "newest":
        stmt = stmt.order_by(Product.id.desc())
    elif sort == "sales":
        stmt = stmt.order_by(Product.sales.desc(), Product.id.desc())
    else:
        stmt = stmt.order_by(Product.sales.desc(), Product.id.desc())

    page_obj = db.paginate(stmt, page=page, per_page=pagesize, error_out=False)
    return ok(
        {
            "list": [product_card(product) for product in page_obj.items],
            "total": page_obj.total,
            "page": page,
            "pagesize": pagesize,
        }
    )


@bp.get("/products/<int:product_id>")
def product(product_id: int):
    product = db.session.get(Product, product_id)
    if product is None or not product.on_sale:
        raise ApiError("商品不存在或已下架", errno=4)

    data = product_detail(product)
    category = product.category
    if category:
        parent = db.session.get(Category, category.pid) if category.pid else None
        data["category"] = {
            "id": category.id,
            "name": category.name,
            "pid": category.pid,
            "parent": {"id": parent.id, "name": parent.name} if parent else None,
        }
    else:
        data["category"] = None

    related = (
        db.session.execute(
            select(Product)
            .where(
                Product.on_sale.is_(True),
                Product.category_id == product.category_id,
                Product.id != product.id,
            )
            .order_by(Product.sales.desc(), Product.id.desc())
            .limit(4)
        )
        .scalars()
        .all()
    )
    data["related"] = [product_card(item) for item in related]
    return ok(data)
