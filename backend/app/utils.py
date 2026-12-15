import os
import uuid
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import current_app, request
from werkzeug.utils import secure_filename

MONEY_QUANT = Decimal("0.01")


class ApiError(Exception):
    """A handled business error. Rendered as the standard API envelope."""

    def __init__(self, message: str, errno: int = 1, http_status: int = 200, data=None):
        super().__init__(message)
        self.message = message
        self.errno = errno
        self.http_status = http_status
        self.data = data


def ok(data=None, errmsg: str = ""):
    return {"errno": 0, "errmsg": errmsg, "data": data}


def fail(errmsg: str, errno: int = 1, data=None):
    return {"errno": errno, "errmsg": errmsg, "data": data}


def get_payload() -> dict:
    payload = request.get_json(silent=True)
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        raise ApiError("请求参数格式不正确")
    return payload


def required_text(payload: dict, key: str, label: str, max_len: int) -> str:
    value = payload.get(key)
    if value is None:
        raise ApiError(f"{label}不能为空")
    value = str(value).strip()
    if not value:
        raise ApiError(f"{label}不能为空")
    if len(value) > max_len:
        raise ApiError(f"{label}不能超过{max_len}个字符")
    return value


def optional_text(payload: dict, key: str, max_len: int, default: str = "") -> str:
    value = payload.get(key, default)
    if value is None:
        value = default
    value = str(value).strip()
    if len(value) > max_len:
        raise ApiError(f"{key}不能超过{max_len}个字符")
    return value


def parse_int(value, label: str, minimum=None, maximum=None) -> int:
    if isinstance(value, bool):
        raise ApiError(f"{label}格式不正确")
    try:
        number = int(value)
        if isinstance(value, float) and not value.is_integer():
            raise ValueError
    except (TypeError, ValueError):
        raise ApiError(f"{label}必须为整数")
    if minimum is not None and number < minimum:
        raise ApiError(f"{label}不能小于{minimum}")
    if maximum is not None and number > maximum:
        raise ApiError(f"{label}不能大于{maximum}")
    return number


def parse_money(value, label: str, allow_empty: bool = False):
    if value is None or value == "":
        if allow_empty:
            return None
        raise ApiError(f"{label}不能为空")
    if isinstance(value, bool):
        raise ApiError(f"{label}格式不正确")
    try:
        amount = Decimal(str(value)).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise ApiError(f"{label}格式不正确")
    if not amount.is_finite() or amount <= 0:
        raise ApiError(f"{label}必须大于0")
    if amount > Decimal("99999999.99"):
        raise ApiError(f"{label}超出允许范围")
    return amount


def parse_bool(value, label: str = "状态") -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str) and value.lower() in ("true", "false", "1", "0"):
        return value.lower() in ("true", "1")
    raise ApiError(f"{label}格式不正确")


def pagination_args() -> tuple:
    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        page = 1
    try:
        pagesize = int(request.args.get("pagesize", 10))
    except (TypeError, ValueError):
        pagesize = 10
    page = max(1, page)
    pagesize = min(50, max(1, pagesize))
    return page, pagesize


def paginated(query, page: int, pagesize: int, serializer):
    total = query.order_by(None).count()
    rows = query.offset((page - 1) * pagesize).limit(pagesize).all()
    return {
        "list": [serializer(row) for row in rows],
        "total": total,
        "page": page,
        "pagesize": pagesize,
    }


def local_image_path(value, label: str = "图片", required: bool = False) -> str:
    value = (value or "").strip()
    if not value:
        if required:
            raise ApiError(f"请上传{label}")
        return ""
    if len(value) > 255:
        raise ApiError(f"{label}地址过长")
    if not value.startswith("/uploads/") or ".." in value or "\\" in value:
        raise ApiError(f"{label}地址不合法，请重新上传")
    return value


def clean_image_list(value) -> list:
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        raise ApiError("商品相册格式不正确")
    if len(value) > 6:
        raise ApiError("商品相册最多上传6张图片")
    return [local_image_path(item, "相册图片") for item in value if str(item or "").strip()]


UPLOAD_TYPE_DIRS = {
    "product": "products",
    "product_picture": "products",
    "category": "categories",
    "category_picture": "categories",
    "avatar": "avatars",
    "admin_avatar": "avatars",
    "banner": "banners",
}


def save_upload(file_storage, upload_type: str = "product") -> str:
    if file_storage is None or not file_storage.filename:
        raise ApiError("请选择要上传的图片")
    subdir = UPLOAD_TYPE_DIRS.get(upload_type)
    if subdir is None:
        raise ApiError("不支持的图片类型")
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        raise ApiError("仅支持 jpg、jpeg、png、gif、webp 格式的图片")
    stream = file_storage.stream
    stream.seek(0, os.SEEK_END)
    size = stream.tell()
    stream.seek(0)
    if size <= 0:
        raise ApiError("图片文件为空")
    if size > current_app.config["MAX_IMAGE_SIZE"]:
        raise ApiError("图片大小不能超过5MB")
    folder = os.path.join(current_app.config["UPLOAD_FOLDER"], subdir)
    os.makedirs(folder, exist_ok=True)
    target_name = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(folder, target_name))
    return f"/uploads/{subdir}/{target_name}"
