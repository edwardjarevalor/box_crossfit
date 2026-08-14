from backend.services.status_classes_service import StatusClassesService


class StatusClassesController:

    @staticmethod
    def create_status(data):
        try:
            status = StatusClassesService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Estatus de clase creado", "status_class": status.to_dict()}, 201

    @staticmethod
    def get_status(id_status_class):
        status = StatusClassesService.get_status(id_status_class)
        if not status:
            return {"error": "Estatus de clase no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def update_status(id_status_class, data):
        try:
            status = StatusClassesService.update_status(id_status_class, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not status:
            return {"error": "Estatus de clase no encontrado"}, 404

        return {"message": "Estatus de clase actualizado", "status_class": status.to_dict()}, 200

    @staticmethod
    def delete_status(id_status_class):
        deleted = StatusClassesService.delete_status(id_status_class)
        if not deleted:
            return {"error": "Estatus de clase no encontrado"}, 404

        return {"message": "Estatus de clase eliminado"}, 200

    @staticmethod
    def list_statuses():
        statuses = StatusClassesService.list_statuses()
        return [item.to_dict() for item in statuses], 200
