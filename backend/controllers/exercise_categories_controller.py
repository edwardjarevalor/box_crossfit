from backend.services.exercise_categories_service import ExerciseCategoriesService


class ExerciseCategoriesController:

    @staticmethod
    def create_category(data):
        try:
            item = ExerciseCategoriesService.create_category(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Categoria creada", "exercise_category": item.to_dict()}, 201

    @staticmethod
    def get_category(id_category):
        item = ExerciseCategoriesService.get_category(id_category)
        if not item:
            return {"error": "Categoria no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_category(id_category, data):
        try:
            item = ExerciseCategoriesService.update_category(id_category, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Categoria no encontrada"}, 404

        return {"message": "Categoria actualizada", "exercise_category": item.to_dict()}, 200

    @staticmethod
    def delete_category(id_category):
        deleted = ExerciseCategoriesService.delete_category(id_category)
        if not deleted:
            return {"error": "Categoria no encontrada"}, 404

        return {"message": "Categoria eliminada"}, 200

    @staticmethod
    def list_categories():
        items = ExerciseCategoriesService.list_categories()
        return [item.to_dict() for item in items], 200
