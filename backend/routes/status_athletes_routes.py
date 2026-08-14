from flask import Blueprint

from backend.controllers.status_athletes_controller import StatusAthletesController
from backend.utils.auth_utils import module_access_required


status_athletes_routes = Blueprint("status_athletes_routes", __name__)


@status_athletes_routes.route("/<int:id_status_athlete>", methods=["GET"])
@module_access_required("system_catalogs", "read")
def get_status_athlete(id_status_athlete):
    return StatusAthletesController.get_status(id_status_athlete)


@status_athletes_routes.route("", methods=["GET"])
@module_access_required("system_catalogs", "read")
def list_status_athletes():
    return StatusAthletesController.list_statuses()
