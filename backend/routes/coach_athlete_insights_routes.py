from flask import Blueprint

from backend.controllers.coach_athlete_insights_controller import CoachAthleteInsightsController
from backend.utils.auth_utils import module_access_required


coach_athlete_insights_routes = Blueprint("coach_athlete_insights_routes", __name__)


@coach_athlete_insights_routes.route("/class/<int:id_class>/athletes", methods=["GET"])
@module_access_required("athlete_insights", "read")
def class_athletes(id_class):
    return CoachAthleteInsightsController.class_athletes(id_class)


@coach_athlete_insights_routes.route("/athlete/<int:id_athlete>", methods=["GET"])
@module_access_required("athlete_insights", "read")
def athlete_details(id_athlete):
    return CoachAthleteInsightsController.athlete_details(id_athlete)
