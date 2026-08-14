from backend.services.catalog_conditions_service import CatalogConditionsService


class CatalogConditionsController:

    @staticmethod
    def create_condition(data):
        try:
            condition = CatalogConditionsService.create_condition(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Condicion creada", "condition": condition.to_dict()}, 201

    @staticmethod
    def get_condition(id_condition):
        condition = CatalogConditionsService.get_condition(id_condition)
        if not condition:
            return {"error": "Condicion no encontrada"}, 404

        return condition.to_dict(), 200

    @staticmethod
    def update_condition(id_condition, data):
        try:
            condition = CatalogConditionsService.update_condition(id_condition, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not condition:
            return {"error": "Condicion no encontrada"}, 404

        return {"message": "Condicion actualizada", "condition": condition.to_dict()}, 200

    @staticmethod
    def delete_condition(id_condition):
        try:
            deleted = CatalogConditionsService.delete_condition(id_condition)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not deleted:
            return {"error": "Condicion no encontrada"}, 404

        return {"message": "Condicion eliminada"}, 200

    @staticmethod
    def list_conditions():
        conditions = CatalogConditionsService.list_conditions()
        return [item.to_dict() for item in conditions], 200
