from backend.services.warmup_exercises_service import WarmupExercisesService


class WarmupExercisesController:

    @staticmethod
    def create_warmup_exercise(data):
        try:
            item = WarmupExercisesService.create_warmup_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio de warmup creado", "warmup_exercise": item.to_dict()}, 201

    @staticmethod
    def get_warmup_exercise(id_warmup_exercise):
        item = WarmupExercisesService.get_warmup_exercise(id_warmup_exercise)
        if not item:
            return {"error": "Ejercicio de warmup no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_warmup_exercise(id_warmup_exercise, data):
        try:
            item = WarmupExercisesService.update_warmup_exercise(id_warmup_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio de warmup no encontrado"}, 404

        return {"message": "Ejercicio de warmup actualizado", "warmup_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_warmup_exercise(id_warmup_exercise):
        deleted = WarmupExercisesService.delete_warmup_exercise(id_warmup_exercise)
        if not deleted:
            return {"error": "Ejercicio de warmup no encontrado"}, 404

        return {"message": "Ejercicio de warmup eliminado"}, 200

    @staticmethod
    def list_warmup_exercises(id_warmup=None):
        items = WarmupExercisesService.list_warmup_exercises(id_warmup=id_warmup)
        return [item.to_dict() for item in items], 200
