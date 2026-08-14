from backend.services.exercise_types_service import ExerciseTypesService


class ExerciseTypesController:

    @staticmethod
    def create_type(data):
        try:
            item = ExerciseTypesService.create_type(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Tipo de ejercicio creado", "exercise_type": item.to_dict()}, 201

    @staticmethod
    def get_type(id_type):
        item = ExerciseTypesService.get_type(id_type)
        if not item:
            return {"error": "Tipo de ejercicio no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_type(id_type, data):
        try:
            item = ExerciseTypesService.update_type(id_type, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Tipo de ejercicio no encontrado"}, 404

        return {"message": "Tipo de ejercicio actualizado", "exercise_type": item.to_dict()}, 200

    @staticmethod
    def delete_type(id_type):
        deleted = ExerciseTypesService.delete_type(id_type)
        if not deleted:
            return {"error": "Tipo de ejercicio no encontrado"}, 404

        return {"message": "Tipo de ejercicio eliminado"}, 200

    @staticmethod
    def list_types():
        items = ExerciseTypesService.list_types()
        return [item.to_dict() for item in items], 200
