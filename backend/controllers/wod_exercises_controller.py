from backend.services.wod_exercises_service import WodExercisesService


class WodExercisesController:

    @staticmethod
    def create_wod_exercise(data):
        try:
            item = WodExercisesService.create_wod_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio de WOD creado", "wod_exercise": item.to_dict()}, 201

    @staticmethod
    def get_wod_exercise(id_wod_exercise):
        item = WodExercisesService.get_wod_exercise(id_wod_exercise)
        if not item:
            return {"error": "Ejercicio de WOD no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_wod_exercise(id_wod_exercise, data):
        try:
            item = WodExercisesService.update_wod_exercise(id_wod_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio de WOD no encontrado"}, 404

        return {"message": "Ejercicio de WOD actualizado", "wod_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_wod_exercise(id_wod_exercise):
        deleted = WodExercisesService.delete_wod_exercise(id_wod_exercise)
        if not deleted:
            return {"error": "Ejercicio de WOD no encontrado"}, 404

        return {"message": "Ejercicio de WOD eliminado"}, 200

    @staticmethod
    def list_wod_exercises(id_wod=None):
        items = WodExercisesService.list_wod_exercises(id_wod=id_wod)
        return [item.to_dict() for item in items], 200
