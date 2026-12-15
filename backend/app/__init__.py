import os

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from .config import Config
from .extensions import cors, db
from .routes import register_blueprints
from .utils import ApiError, fail


def create_app(test_config=None):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    app.json.ensure_ascii = False
    app.config.setdefault("PROPAGATE_EXCEPTIONS", False)

    db.init_app(app)
    origins = app.config.get("CORS_ORIGINS", "*")
    if isinstance(origins, str):
        origins = [origin.strip() for origin in origins.split(",") if origin.strip()]
    cors.init_app(app, resources={r"/api/*": {"origins": origins}})

    for subdir in ("products", "categories", "avatars", "banners"):
        os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], subdir), exist_ok=True)

    register_blueprints(app)

    @app.get("/")
    def index():
        return jsonify(
            {
                "name": "晴川优品电商系统 API",
                "health": "/api/health",
                "frontend": "http://127.0.0.1:5173",
                "admin": "http://127.0.0.1:5174",
            }
        )

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename, max_age=3600)

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return jsonify(fail(error.message, error.errno, error.data)), error.http_status

    @app.errorhandler(413)
    def handle_too_large(error):
        return jsonify(fail("上传文件过大，图片大小不能超过5MB", 1)), 413

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            if error.code == 404:
                return jsonify(fail("请求的接口不存在", 4)), 200
            if error.code == 405:
                return jsonify(fail("请求方法不允许", 1)), 200
            return jsonify(fail(error.description or "请求失败", 1)), error.code
        db.session.rollback()
        app.logger.exception("Unhandled API error")
        return jsonify(fail("服务器内部错误，请稍后重试", 1)), 500

    return app
