from backend.services.box_status_service import BoxStatusService


class BoxStatusController:

    @staticmethod
    def create_status(data):
        try:
            item = BoxStatusService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Box status creado", "box_status": item.to_dict()}, 201

    @staticmethod
    def get_status(id_box_status):
        item = BoxStatusService.get_status(id_box_status)
        if not item:
            return {"error": "Box status no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_status(id_box_status, data):
        try:
            item = BoxStatusService.update_status(id_box_status, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Box status no encontrado"}, 404

        return {"message": "Box status actualizado", "box_status": item.to_dict()}, 200

    @staticmethod
    def delete_status(id_box_status):
        deleted = BoxStatusService.delete_status(id_box_status)
        if not deleted:
            return {"error": "Box status no encontrado"}, 404

        return {"message": "Box status eliminado"}, 200

    @staticmethod
    def list_statuses():
        items = BoxStatusService.list_statuses()
        return [item.to_dict() for item in items], 200
