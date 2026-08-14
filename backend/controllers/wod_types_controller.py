from backend.services.wod_types_service import WodTypesService


class WodTypesController:

    @staticmethod
    def create_wod_type(data):
        try:
            item = WodTypesService.create_wod_type(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Tipo de WOD creado", "wod_type": item.to_dict()}, 201

    @staticmethod
    def get_wod_type(id_wod_type):
        item = WodTypesService.get_wod_type(id_wod_type)
        if not item:
            return {"error": "Tipo de WOD no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_wod_type(id_wod_type, data):
        try:
            item = WodTypesService.update_wod_type(id_wod_type, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Tipo de WOD no encontrado"}, 404

        return {"message": "Tipo de WOD actualizado", "wod_type": item.to_dict()}, 200

    @staticmethod
    def delete_wod_type(id_wod_type):
        deleted = WodTypesService.delete_wod_type(id_wod_type)
        if not deleted:
            return {"error": "Tipo de WOD no encontrado"}, 404

        return {"message": "Tipo de WOD eliminado"}, 200

    @staticmethod
    def list_wod_types():
        items = WodTypesService.list_wod_types()
        return [item.to_dict() for item in items], 200
