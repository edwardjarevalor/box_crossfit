from backend.services.exercises_service import ExercisesService
from backend.services.exercise_catalog_import_service import ExerciseCatalogImportService


class ExercisesController:

    @staticmethod
    def create_exercise(data):
        try:
            item = ExercisesService.create_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio creado", "exercise": item.to_dict()}, 201

    @staticmethod
    def get_exercise(id_exercise):
        item = ExercisesService.get_exercise(id_exercise)
        if not item:
            return {"error": "Ejercicio no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_exercise(id_exercise, data):
        try:
            item = ExercisesService.update_exercise(id_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio no encontrado"}, 404

        return {"message": "Ejercicio actualizado", "exercise": item.to_dict()}, 200

    @staticmethod
    def delete_exercise(id_exercise):
        deleted = ExercisesService.delete_exercise(id_exercise)
        if not deleted:
            return {"error": "Ejercicio no encontrado"}, 404

        return {"message": "Ejercicio eliminado"}, 200

    @staticmethod
    def list_exercises():
        items = ExercisesService.list_exercises()
        return [item.to_dict() for item in items], 200

    @staticmethod
    def import_catalog():
        try:
            summary = ExerciseCatalogImportService.import_catalog()
        except Exception as error:
            return {"error": f"No se pudo importar el catálogo: {error}"}, 500

        return {"message": "Catálogo de ejercicios importado", "summary": summary}, 200
