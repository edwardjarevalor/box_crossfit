from flask import Blueprint

from backend.routes.coach_athlete_insights_routes import coach_athlete_insights_routes


coach_athlete_insights_bp = Blueprint(
    "coach_athlete_insights_bp",
    __name__,
    url_prefix="/coach-athlete-insights",
)
coach_athlete_insights_bp.register_blueprint(coach_athlete_insights_routes)
