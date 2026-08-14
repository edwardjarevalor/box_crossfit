from flask import Blueprint

from backend.routes.class_sessions_routes import class_sessions_routes


class_sessions_bp = Blueprint(
    "class_sessions_bp",
    __name__,
    url_prefix="/class-sessions",
)
class_sessions_bp.register_blueprint(class_sessions_routes)
