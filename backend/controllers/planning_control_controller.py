from backend.services.planning_control_service import PlanningControlService


class PlanningControlController:

    @staticmethod
    def create_planning_item(data):
        try:
            item = PlanningControlService.create_planning_item(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Planning control creado", "planning_item": item.to_dict()}, 201

    @staticmethod
    def get_planning_item(id_planning):
        item = PlanningControlService.get_planning_item(id_planning)
        if not item:
            return {"error": "Planning control no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_planning_item(id_planning, data):
        try:
            item = PlanningControlService.update_planning_item(id_planning, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Planning control no encontrado"}, 404

        return {"message": "Planning control actualizado", "planning_item": item.to_dict()}, 200

    @staticmethod
    def delete_planning_item(id_planning):
        deleted = PlanningControlService.delete_planning_item(id_planning)
        if not deleted:
            return {"error": "Planning control no encontrado"}, 404

        return {"message": "Planning control eliminado"}, 200

    @staticmethod
    def list_planning_items(date_from=None, date_to=None):
        try:
            items = PlanningControlService.list_planning_items(date_from=date_from, date_to=date_to)
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in items], 200

    @staticmethod
    def validate_planning_item(id_planning):
        try:
            result = PlanningControlService.validate_planning_item(id_planning)
        except ValueError as error:
            return {"error": str(error)}, 400

        if result is None:
            return {"error": "Planning control no encontrado"}, 404

        return result, 200
