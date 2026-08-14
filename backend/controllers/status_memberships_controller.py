from backend.services.status_memberships_service import StatusMembershipsService


class StatusMembershipsController:

    @staticmethod
    def create_status(data):
        try:
            status = StatusMembershipsService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Estatus de membresia creado", "status_membership": status.to_dict()}, 201

    @staticmethod
    def get_status(id_status_membership):
        status = StatusMembershipsService.get_status(id_status_membership)
        if not status:
            return {"error": "Estatus de membresia no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def update_status(id_status_membership, data):
        try:
            status = StatusMembershipsService.update_status(id_status_membership, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not status:
            return {"error": "Estatus de membresia no encontrado"}, 404

        return {"message": "Estatus de membresia actualizado", "status_membership": status.to_dict()}, 200

    @staticmethod
    def delete_status(id_status_membership):
        deleted = StatusMembershipsService.delete_status(id_status_membership)
        if not deleted:
            return {"error": "Estatus de membresia no encontrado"}, 404

        return {"message": "Estatus de membresia eliminado"}, 200

    @staticmethod
    def list_statuses():
        items = StatusMembershipsService.list_statuses()
        return [item.to_dict() for item in items], 200
