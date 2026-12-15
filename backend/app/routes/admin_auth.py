from datetime import datetime

from flask import Blueprint, g, request

from ..auth_helpers import auth_required, create_access_token
from ..extensions import db
from ..models import Admin
from ..serializers import admin_public
from ..utils import (
    ApiError,
    get_payload,
    local_image_path,
    ok,
    required_text,
    save_upload,
)

bp = Blueprint("admin_auth", __name__, url_prefix="/api/admin")


def _new_password(payload: dict, key: str, label: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ApiError(f"{label}不能为空")
    if len(value) < 6 or len(value) > 32:
        raise ApiError(f"{label}长度需为6~32个字符")
    return value


@bp.post("/login")
def admin_login():
    payload = get_payload()
    username = required_text(payload, "username", "用户名", 32)
    password = payload.get("password")
    if not isinstance(password, str) or not password:
        raise ApiError("密码不能为空")
    admin = Admin.query.filter_by(username=username).first()
    if admin is None or not admin.check_password(password):
        raise ApiError("用户名或密码错误")
    admin.last_login_at = datetime.now()
    admin.last_login_ip = request.remote_addr or ""
    db.session.commit()
    return ok(
        {
            "token": create_access_token(admin.id, "admin"),
            "admin": admin_public(admin),
        },
        "登录成功",
    )


@bp.get("/admin")
@auth_required("admin")
def admin_info():
    return ok(admin_public(g.current_user))


@bp.post("/admin/changePassword")
@auth_required("admin")
def admin_change_password():
    payload = get_payload()
    old_password = payload.get("old_password")
    if not isinstance(old_password, str) or not old_password:
        raise ApiError("请输入原密码")
    if not g.current_user.check_password(old_password):
        raise ApiError("原密码不正确")
    new_password = _new_password(payload, "new_password", "新密码")
    if new_password == old_password:
        raise ApiError("新密码不能与原密码相同")
    g.current_user.set_password(new_password)
    db.session.commit()
    return ok(True, "密码修改成功，请重新登录")


@bp.post("/admin/changeAvatar")
@auth_required("admin")
def admin_change_avatar():
    payload = get_payload()
    g.current_user.avatar = local_image_path(payload.get("avatar"), "头像")
    db.session.commit()
    return ok(admin_public(g.current_user), "头像已更新")


@bp.post("/upload/picture")
@auth_required("admin")
def admin_upload_picture():
    file = request.files.get("file")
    upload_type = request.form.get("type", "product")
    path = save_upload(file, upload_type)
    return ok({"path": path, "url": path, "savepath": path}, "图片上传成功")
