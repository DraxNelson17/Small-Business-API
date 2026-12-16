from flask import Flask

from config import Config

from .errors import register_error_handlers
from .extensions import db, jwt, swagger


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    swagger.init_app(app)

    from .routes import auth, customers, products
    app.register_blueprint(auth.bp)
    app.register_blueprint(customers.bp)
    app.register_blueprint(products.bp)

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return {"name": "Small Business API", "docs": "/docs/"}

    return app
