from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, request

from .extensions import db
from .models import Admin, User
from .utils import fail


def create_access_token(identity_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(identity_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(days=current_app.config["JWT_EXPIRE_DAYS"]),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")


def _extract_token() -> str:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()
    # Kept for compatibility with the reference project's custom "jwt" header.
    return (request.headers.get("jwt") or "").strip()


def auth_required(role: str):
    """Authenticate a JWT and load the matching admin/user into flask.g."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            token = _extract_token()
            if not token:
                return fail("请先登录", 2)
            try:
                payload = jwt.decode(
                    token,
                    current_app.config["JWT_SECRET"],
                    algorithms=["HS256"],
                    options={"require": ["exp", "sub"]},
                )
            except jwt.ExpiredSignatureError:
                return fail("登录已过期，请重新登录", 2)
            except jwt.InvalidTokenError:
                return fail("登录凭证无效，请重新登录", 2)

            if payload.get("role") != role:
                return fail("登录身份不匹配，请重新登录", 2)

            try:
                identity_id = int(payload.get("sub"))
            except (TypeError, ValueError):
                return fail("登录凭证无效，请重新登录", 2)

            if role == "admin":
                identity = db.session.get(Admin, identity_id)
                if not identity:
                    return fail("管理员账号不存在，请重新登录", 2)
            else:
                identity = db.session.get(User, identity_id)
                if not identity:
                    return fail("账号不存在，请重新登录", 2)
                if identity.status != 1:
                    return fail("账号已被禁用，请联系管理员", 2)

            g.current_user = identity
            g.current_role = role
            return view(*args, **kwargs)

        return wrapper

    return decorator
