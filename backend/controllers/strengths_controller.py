from backend.services.strengths_service import StrengthsService


class StrengthsController:

    @staticmethod
    def create_strength(data):
        try:
            item = StrengthsService.create_strength(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Strength creado", "strength": item.to_dict()}, 201

    @staticmethod
    def get_strength(id_strength):
        item = StrengthsService.get_strength(id_strength)
        if not item:
            return {"error": "Strength no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_strength(id_strength, data):
        try:
            item = StrengthsService.update_strength(id_strength, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Strength no encontrado"}, 404

        return {"message": "Strength actualizado", "strength": item.to_dict()}, 200

    @staticmethod
    def delete_strength(id_strength):
        deleted = StrengthsService.delete_strength(id_strength)
        if not deleted:
            return {"error": "Strength no encontrado"}, 404

        return {"message": "Strength eliminado"}, 200

    @staticmethod
    def list_strengths():
        items = StrengthsService.list_strengths()
        return [item.to_dict() for item in items], 200
