from flask import Blueprint

from backend.controllers.coach_training_library_controller import CoachTrainingLibraryController
from backend.utils.auth_utils import module_access_required


coach_training_library_routes = Blueprint("coach_training_library_routes", __name__)


@coach_training_library_routes.route("", methods=["GET"])
@module_access_required("training_library", "read")
def coach_training_library():
    return CoachTrainingLibraryController.library()
