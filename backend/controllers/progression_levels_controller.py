from backend.services.progression_levels_service import ProgressionLevelsService


class ProgressionLevelsController:

    @staticmethod
    def create_level(data):
        try:
            item = ProgressionLevelsService.create_level(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Nivel de progresion creado", "progression_level": item.to_dict()}, 201

    @staticmethod
    def get_level(id_progression):
        item = ProgressionLevelsService.get_level(id_progression)
        if not item:
            return {"error": "Nivel de progresion no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_level(id_progression, data):
        try:
            item = ProgressionLevelsService.update_level(id_progression, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Nivel de progresion no encontrado"}, 404

        return {"message": "Nivel de progresion actualizado", "progression_level": item.to_dict()}, 200

    @staticmethod
    def delete_level(id_progression):
        deleted = ProgressionLevelsService.delete_level(id_progression)
        if not deleted:
            return {"error": "Nivel de progresion no encontrado"}, 404

        return {"message": "Nivel de progresion eliminado"}, 200

    @staticmethod
    def list_levels():
        items = ProgressionLevelsService.list_levels()
        return [item.to_dict() for item in items], 200
