from flask import Blueprint

from backend.routes.coach_training_library_routes import coach_training_library_routes


coach_training_library_bp = Blueprint(
    "coach_training_library_bp",
    __name__,
    url_prefix="/coach-training-library",
)
coach_training_library_bp.register_blueprint(coach_training_library_routes)
