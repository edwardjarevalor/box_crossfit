from backend.services.audit_log_json_service import AuditLogJsonService


class AuditLogJsonController:

    @staticmethod
    def create_audit_event(data):
        try:
            item = AuditLogJsonService.create_audit_event(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Evento de auditoria creado", "audit_event": item.to_dict()}, 201

    @staticmethod
    def get_audit_event(id_audit):
        item = AuditLogJsonService.get_audit_event(id_audit)
        if not item:
            return {"error": "Evento de auditoria no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def list_audit_events(
        table_name=None,
        action_type=None,
        changed_by=None,
        id_box=None,
        changed_at_from=None,
        changed_at_to=None,
    ):
        try:
            items = AuditLogJsonService.list_audit_events(
                table_name=table_name,
                action_type=action_type,
                changed_by=changed_by,
                id_box=id_box,
                changed_at_from=changed_at_from,
                changed_at_to=changed_at_to,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in items], 200
