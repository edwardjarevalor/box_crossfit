from backend.services.complementary_exercises_service import ComplementaryExercisesService


class ComplementaryExercisesController:

    @staticmethod
    def create_complementary_exercise(data):
        try:
            item = ComplementaryExercisesService.create_complementary_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio complementario creado", "complementary_exercise": item.to_dict()}, 201

    @staticmethod
    def get_complementary_exercise(id_complementary_exercise):
        item = ComplementaryExercisesService.get_complementary_exercise(id_complementary_exercise)
        if not item:
            return {"error": "Ejercicio complementario no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_complementary_exercise(id_complementary_exercise, data):
        try:
            item = ComplementaryExercisesService.update_complementary_exercise(id_complementary_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio complementario no encontrado"}, 404

        return {"message": "Ejercicio complementario actualizado", "complementary_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_complementary_exercise(id_complementary_exercise):
        deleted = ComplementaryExercisesService.delete_complementary_exercise(id_complementary_exercise)
        if not deleted:
            return {"error": "Ejercicio complementario no encontrado"}, 404

        return {"message": "Ejercicio complementario eliminado"}, 200

    @staticmethod
    def list_complementary_exercises(id_complementary=None):
        items = ComplementaryExercisesService.list_complementary_exercises(id_complementary=id_complementary)
        return [item.to_dict() for item in items], 200
