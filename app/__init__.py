from flask import Flask
from .config import Config
from .db import close_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Teardown DB connection
    app.teardown_appcontext(close_db)

    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.conge import conge_bp
    from .routes.permission import permission_bp
    from .routes.pointage import pointage_bp
    from .routes.utilisateur import utilisateur_bp
    from .routes.notification import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(conge_bp)
    app.register_blueprint(permission_bp)
    app.register_blueprint(pointage_bp)
    app.register_blueprint(utilisateur_bp)
    app.register_blueprint(notification_bp)

    return app
