from backend.services.strength_exercises_service import StrengthExercisesService


class StrengthExercisesController:

    @staticmethod
    def create_strength_exercise(data):
        try:
            item = StrengthExercisesService.create_strength_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio de fuerza creado", "strength_exercise": item.to_dict()}, 201

    @staticmethod
    def get_strength_exercise(id_strength_exercise):
        item = StrengthExercisesService.get_strength_exercise(id_strength_exercise)
        if not item:
            return {"error": "Ejercicio de fuerza no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_strength_exercise(id_strength_exercise, data):
        try:
            item = StrengthExercisesService.update_strength_exercise(id_strength_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio de fuerza no encontrado"}, 404

        return {"message": "Ejercicio de fuerza actualizado", "strength_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_strength_exercise(id_strength_exercise):
        deleted = StrengthExercisesService.delete_strength_exercise(id_strength_exercise)
        if not deleted:
            return {"error": "Ejercicio de fuerza no encontrado"}, 404

        return {"message": "Ejercicio de fuerza eliminado"}, 200

    @staticmethod
    def list_strength_exercises(id_strength=None):
        items = StrengthExercisesService.list_strength_exercises(id_strength=id_strength)
        return [item.to_dict() for item in items], 200
