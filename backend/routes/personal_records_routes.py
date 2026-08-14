from flask import Blueprint, request

from backend.controllers.personal_records_controller import PersonalRecordsController
from backend.utils.auth_utils import module_access_required


personal_records_routes = Blueprint("personal_records_routes", __name__)


@personal_records_routes.route("", methods=["POST"])
@module_access_required("performance_tracker", "write")
def create_personal_record():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PersonalRecordsController.create_personal_record(data)


@personal_records_routes.route("/<int:id_pr>", methods=["GET"])
@module_access_required("performance_tracker", "read")
def get_personal_record(id_pr):
    return PersonalRecordsController.get_personal_record(id_pr)


@personal_records_routes.route("/<int:id_pr>", methods=["PUT"])
@module_access_required("performance_tracker", "write")
def update_personal_record(id_pr):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PersonalRecordsController.update_personal_record(id_pr, data)


@personal_records_routes.route("/<int:id_pr>", methods=["DELETE"])
@module_access_required("performance_tracker", "write")
def delete_personal_record(id_pr):
    return PersonalRecordsController.delete_personal_record(id_pr)


@personal_records_routes.route("", methods=["GET"])
@module_access_required("performance_tracker", "read")
def list_personal_records():
    def parse_int(value, field):
        if value in (None, ""):
            return None, None
        try:
            return int(value), None
        except ValueError:
            return None, {"error": f"{field} debe ser entero"}

    id_athlete, error = parse_int(request.args.get("id_athlete"), "id_athlete")
    if error:
        return error, 400

    id_exercise, error = parse_int(request.args.get("id_exercise"), "id_exercise")
    if error:
        return error, 400

    id_pr_type, error = parse_int(request.args.get("id_pr_type"), "id_pr_type")
    if error:
        return error, 400

    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    return PersonalRecordsController.list_personal_records(
        id_athlete=id_athlete,
        id_exercise=id_exercise,
        id_pr_type=id_pr_type,
        date_from=date_from,
        date_to=date_to,
    )
