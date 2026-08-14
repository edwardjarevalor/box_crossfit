from flask import Blueprint

from backend.routes.wod_exercises_routes import wod_exercises_routes


wod_exercises_bp = Blueprint(
    "wod_exercises_bp",
    __name__,
    url_prefix="/wod-exercises",
)
wod_exercises_bp.register_blueprint(wod_exercises_routes)
