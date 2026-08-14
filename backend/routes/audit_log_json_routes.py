from flask import Blueprint, request

from backend.controllers.audit_log_json_controller import AuditLogJsonController
from backend.utils.auth_utils import module_access_required


audit_log_json_routes = Blueprint("audit_log_json_routes", __name__)


@audit_log_json_routes.route("", methods=["POST"])
@module_access_required("audit_compliance", "write")
def create_audit_event():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AuditLogJsonController.create_audit_event(data)


@audit_log_json_routes.route("/<int:id_audit>", methods=["GET"])
@module_access_required("audit_compliance", "read")
def get_audit_event(id_audit):
    return AuditLogJsonController.get_audit_event(id_audit)


@audit_log_json_routes.route("", methods=["GET"])
@module_access_required("audit_compliance", "read")
def list_audit_events():
    def parse_int(value, field):
        if value in (None, ""):
            return None, None
        try:
            return int(value), None
        except ValueError:
            return None, {"error": f"{field} debe ser entero"}

    changed_by, error = parse_int(request.args.get("changed_by"), "changed_by")
    if error:
        return error, 400

    id_box, error = parse_int(request.args.get("id_box"), "id_box")
    if error:
        return error, 400

    table_name = request.args.get("table_name")
    action_type = request.args.get("action_type")
    changed_at_from = request.args.get("changed_at_from")
    changed_at_to = request.args.get("changed_at_to")

    return AuditLogJsonController.list_audit_events(
        table_name=table_name,
        action_type=action_type,
        changed_by=changed_by,
        id_box=id_box,
        changed_at_from=changed_at_from,
        changed_at_to=changed_at_to,
    )
