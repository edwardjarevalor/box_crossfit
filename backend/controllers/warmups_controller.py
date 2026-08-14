from backend.services.warmups_service import WarmupsService


class WarmupsController:

    @staticmethod
    def create_warmup(data):
        try:
            item = WarmupsService.create_warmup(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Warmup creado", "warmup": item.to_dict()}, 201

    @staticmethod
    def get_warmup(id_warmup):
        item = WarmupsService.get_warmup(id_warmup)
        if not item:
            return {"error": "Warmup no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_warmup(id_warmup, data):
        try:
            item = WarmupsService.update_warmup(id_warmup, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Warmup no encontrado"}, 404

        return {"message": "Warmup actualizado", "warmup": item.to_dict()}, 200

    @staticmethod
    def delete_warmup(id_warmup):
        deleted = WarmupsService.delete_warmup(id_warmup)
        if not deleted:
            return {"error": "Warmup no encontrado"}, 404

        return {"message": "Warmup eliminado"}, 200

    @staticmethod
    def list_warmups():
        items = WarmupsService.list_warmups()
        return [item.to_dict() for item in items], 200
