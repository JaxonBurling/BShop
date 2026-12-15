from .admin_auth import bp as admin_auth_bp
from .admin_catalog import bp as admin_catalog_bp
from .admin_manage import bp as admin_manage_bp
from .auth_routes import bp as auth_bp
from .cart_routes import bp as cart_bp
from .order_routes import bp as orders_bp
from .public import bp as public_bp

ALL_BLUEPRINTS = (
    public_bp,
    auth_bp,
    cart_bp,
    orders_bp,
    admin_auth_bp,
    admin_catalog_bp,
    admin_manage_bp,
)


def register_blueprints(app):
    for blueprint in ALL_BLUEPRINTS:
        app.register_blueprint(blueprint)
