from backend.services.cooldown_exercises_service import CooldownExercisesService


class CooldownExercisesController:

    @staticmethod
    def create_cooldown_exercise(data):
        try:
            item = CooldownExercisesService.create_cooldown_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio de cooldown creado", "cooldown_exercise": item.to_dict()}, 201

    @staticmethod
    def get_cooldown_exercise(id_cooldown_exercise):
        item = CooldownExercisesService.get_cooldown_exercise(id_cooldown_exercise)
        if not item:
            return {"error": "Ejercicio de cooldown no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_cooldown_exercise(id_cooldown_exercise, data):
        try:
            item = CooldownExercisesService.update_cooldown_exercise(id_cooldown_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio de cooldown no encontrado"}, 404

        return {"message": "Ejercicio de cooldown actualizado", "cooldown_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_cooldown_exercise(id_cooldown_exercise):
        deleted = CooldownExercisesService.delete_cooldown_exercise(id_cooldown_exercise)
        if not deleted:
            return {"error": "Ejercicio de cooldown no encontrado"}, 404

        return {"message": "Ejercicio de cooldown eliminado"}, 200

    @staticmethod
    def list_cooldown_exercises(id_cooldown=None):
        items = CooldownExercisesService.list_cooldown_exercises(id_cooldown=id_cooldown)
        return [item.to_dict() for item in items], 200
