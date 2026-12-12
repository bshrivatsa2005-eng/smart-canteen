
"""Flask application factory for Smart Canteen."""

from flask import Flask, render_template

from app.auth_utils import load_logged_in_user
from app.config import Config
from app.db import init_app as init_db_app
from app.db import init_db
from app.menu_data import format_paise

from app.routes.admin_routes import admin_bp
from app.routes.auth_routes import auth_bp
from app.routes.cart_routes import cart_bp
from app.routes.main_routes import main_bp
from app.routes.order_routes import order_bp


def create_app(test_config=None):
    """Create and configure the Flask application instance."""

    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    init_db_app(app)

    with app.app_context():
        init_db()

    app.before_request(load_logged_in_user)
    app.jinja_env.filters["rupees"] = format_paise

    # Register all application routes
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    return app
