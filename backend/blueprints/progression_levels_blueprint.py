from flask import Blueprint

from backend.routes.progression_levels_routes import progression_levels_routes


progression_levels_bp = Blueprint(
    "progression_levels_bp",
    __name__,
    url_prefix="/progression-levels",
)
progression_levels_bp.register_blueprint(progression_levels_routes)
