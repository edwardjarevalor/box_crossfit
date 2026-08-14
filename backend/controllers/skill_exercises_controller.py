from backend.services.skill_exercises_service import SkillExercisesService


class SkillExercisesController:

    @staticmethod
    def create_skill_exercise(data):
        try:
            item = SkillExercisesService.create_skill_exercise(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Ejercicio de habilidad creado", "skill_exercise": item.to_dict()}, 201

    @staticmethod
    def get_skill_exercise(id_skill_exercise):
        item = SkillExercisesService.get_skill_exercise(id_skill_exercise)
        if not item:
            return {"error": "Ejercicio de habilidad no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_skill_exercise(id_skill_exercise, data):
        try:
            item = SkillExercisesService.update_skill_exercise(id_skill_exercise, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Ejercicio de habilidad no encontrado"}, 404

        return {"message": "Ejercicio de habilidad actualizado", "skill_exercise": item.to_dict()}, 200

    @staticmethod
    def delete_skill_exercise(id_skill_exercise):
        deleted = SkillExercisesService.delete_skill_exercise(id_skill_exercise)
        if not deleted:
            return {"error": "Ejercicio de habilidad no encontrado"}, 404

        return {"message": "Ejercicio de habilidad eliminado"}, 200

    @staticmethod
    def list_skill_exercises(id_skill=None):
        items = SkillExercisesService.list_skill_exercises(id_skill=id_skill)
        return [item.to_dict() for item in items], 200
