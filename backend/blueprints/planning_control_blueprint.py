from flask import Blueprint

from backend.routes.planning_control_routes import planning_control_routes


planning_control_bp = Blueprint(
    "planning_control_bp",
    __name__,
    url_prefix="/planning-control",
)
planning_control_bp.register_blueprint(planning_control_routes)
