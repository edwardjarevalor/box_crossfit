from backend.services.pr_types_service import PrTypesService


class PrTypesController:

    @staticmethod
    def create_pr_type(data):
        try:
            item = PrTypesService.create_pr_type(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Tipo de PR creado", "pr_type": item.to_dict()}, 201

    @staticmethod
    def get_pr_type(id_pr_type):
        item = PrTypesService.get_pr_type(id_pr_type)
        if not item:
            return {"error": "Tipo de PR no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_pr_type(id_pr_type, data):
        try:
            item = PrTypesService.update_pr_type(id_pr_type, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Tipo de PR no encontrado"}, 404

        return {"message": "Tipo de PR actualizado", "pr_type": item.to_dict()}, 200

    @staticmethod
    def delete_pr_type(id_pr_type):
        deleted = PrTypesService.delete_pr_type(id_pr_type)
        if not deleted:
            return {"error": "Tipo de PR no encontrado"}, 404

        return {"message": "Tipo de PR eliminado"}, 200

    @staticmethod
    def list_pr_types():
        items = PrTypesService.list_pr_types()
        return [item.to_dict() for item in items], 200
