from backend.services.wods_service import WodsService


class WodsController:

    @staticmethod
    def create_wod(data):
        try:
            item = WodsService.create_wod(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "WOD creado", "wod": item.to_dict()}, 201

    @staticmethod
    def get_wod(id_wod):
        item = WodsService.get_wod(id_wod)
        if not item:
            return {"error": "WOD no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_wod(id_wod, data):
        try:
            item = WodsService.update_wod(id_wod, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "WOD no encontrado"}, 404

        return {"message": "WOD actualizado", "wod": item.to_dict()}, 200

    @staticmethod
    def delete_wod(id_wod):
        deleted = WodsService.delete_wod(id_wod)
        if not deleted:
            return {"error": "WOD no encontrado"}, 404

        return {"message": "WOD eliminado"}, 200

    @staticmethod
    def list_wods():
        items = WodsService.list_wods()
        return [item.to_dict() for item in items], 200
