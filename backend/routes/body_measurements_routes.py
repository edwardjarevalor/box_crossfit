from flask import Blueprint, request

from backend.controllers.body_measurements_controller import BodyMeasurementsController
from backend.utils.auth_utils import module_access_required


body_measurements_routes = Blueprint("body_measurements_routes", __name__)


@body_measurements_routes.route("", methods=["POST"])
@module_access_required("performance_tracker", "write")
def create_body_measurement():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BodyMeasurementsController.create_measurement(data)


@body_measurements_routes.route("/<int:id_measurement>", methods=["GET"])
@module_access_required("performance_tracker", "read")
def get_body_measurement(id_measurement):
    return BodyMeasurementsController.get_measurement(id_measurement)


@body_measurements_routes.route("/<int:id_measurement>", methods=["PUT"])
@module_access_required("performance_tracker", "write")
def update_body_measurement(id_measurement):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BodyMeasurementsController.update_measurement(id_measurement, data)


@body_measurements_routes.route("/<int:id_measurement>", methods=["DELETE"])
@module_access_required("performance_tracker", "write")
def delete_body_measurement(id_measurement):
    return BodyMeasurementsController.delete_measurement(id_measurement)


@body_measurements_routes.route("", methods=["GET"])
@module_access_required("performance_tracker", "read")
def list_body_measurements():
    id_athlete = request.args.get("id_athlete")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    if id_athlete in (None, ""):
        parsed_id_athlete = None
    else:
        try:
            parsed_id_athlete = int(id_athlete)
        except ValueError:
            return {"error": "id_athlete debe ser entero"}, 400

    return BodyMeasurementsController.list_measurements(
        id_athlete=parsed_id_athlete,
        date_from=date_from,
        date_to=date_to,
    )
