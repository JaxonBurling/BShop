import re

from flask import Blueprint, g, request

from ..auth_helpers import auth_required, create_access_token
from ..extensions import db
from ..models import User
from ..serializers import user_public
from ..utils import (
    ApiError,
    get_payload,
    local_image_path,
    ok,
    optional_text,
    required_text,
    save_upload,
)

bp = Blueprint("auth", __name__, url_prefix="/api")

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
PHONE_RE = re.compile(r"^[0-9+\- ]{6,20}$")


def _password(payload: dict, key: str, label: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ApiError(f"{label}不能为空")
    if len(value) < 6 or len(value) > 32:
        raise ApiError(f"{label}长度需为6~32个字符")
    return value


def _validate_phone(phone: str, required: bool = False) -> str:
    phone = phone.strip()
    if not phone:
        if required:
            raise ApiError("手机号不能为空")
        return ""
    if not PHONE_RE.match(phone):
        raise ApiError("手机号格式不正确")
    return phone


@bp.post("/auth/register")
def register():
    payload = get_payload()
    username = required_text(payload, "username", "用户名", 20)
    if not USERNAME_RE.match(username):
        raise ApiError("用户名需为3~20位字母、数字或下划线")
    password = _password(payload, "password", "密码")
    nickname = optional_text(payload, "nickname", 20) or username
    phone = _validate_phone(optional_text(payload, "phone", 20))
    if User.query.filter_by(username=username).first():
        raise ApiError("用户名已存在，请更换一个")

    user = User(username=username, nickname=nickname, phone=phone, avatar="", status=1)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return ok(
        {
            "token": create_access_token(user.id, "user"),
            "user": user_public(user),
        },
        "注册成功",
    )


@bp.post("/auth/login")
def login():
    payload = get_payload()
    username = required_text(payload, "username", "用户名", 20)
    password = payload.get("password")
    if not isinstance(password, str) or not password:
        raise ApiError("密码不能为空")
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        raise ApiError("用户名或密码错误")
    if user.status != 1:
        raise ApiError("账号已被禁用，请联系管理员")
    return ok(
        {
            "token": create_access_token(user.id, "user"),
            "user": user_public(user),
        },
        "登录成功",
    )


@bp.get("/me")
@auth_required("user")
def me():
    return ok(user_public(g.current_user))


@bp.put("/me")
@auth_required("user")
def update_me():
    payload = get_payload()
    user = g.current_user
    keys = {"nickname", "phone", "avatar"} & set(payload.keys())
    if not keys:
        raise ApiError("没有需要更新的资料")
    if "nickname" in payload:
        nickname = required_text(payload, "nickname", "昵称", 20)
        user.nickname = nickname
    if "phone" in payload:
        user.phone = _validate_phone(optional_text(payload, "phone", 20))
    if "avatar" in payload:
        user.avatar = local_image_path(payload.get("avatar"), "头像")
    db.session.commit()
    return ok(user_public(user), "个人资料已更新")


@bp.post("/me/password")
@auth_required("user")
def change_password():
    payload = get_payload()
    old_password = payload.get("old_password")
    if not isinstance(old_password, str) or not old_password:
        raise ApiError("请输入原密码")
    if not g.current_user.check_password(old_password):
        raise ApiError("原密码不正确")
    new_password = _password(payload, "new_password", "新密码")
    if new_password == old_password:
        raise ApiError("新密码不能与原密码相同")
    g.current_user.set_password(new_password)
    db.session.commit()
    return ok(True, "密码修改成功，请重新登录")


@bp.post("/upload")
@auth_required("user")
def upload_avatar():
    file = request.files.get("file")
    path = save_upload(file, "avatar")
    return ok({"path": path, "url": path}, "图片上传成功")
