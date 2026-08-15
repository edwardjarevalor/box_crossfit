from flask import g

from backend.services.medical_conditions_service import MedicalConditionsService


class MedicalConditionsController:

    @staticmethod
    def create_medical_condition(data):
        try:
            result = MedicalConditionsService.create_medical_condition(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {
            "message": "Registro de condiciones medicas actualizado",
            "medical_conditions": [item.to_dict() for item in result["created"]],
            "created_count": result["created_count"],
            "skipped_condition_ids": result["skipped_condition_ids"],
            "record": result["record"],
        }, 201

    @staticmethod
    def get_medical_condition(id_medical_condition):
        medical_condition = MedicalConditionsService.get_medical_condition(id_medical_condition, actor=g.current_user)
        if not medical_condition:
            return {"error": "Condicion medica no encontrada"}, 404

        return medical_condition.to_dict(), 200

    @staticmethod
    def update_medical_condition(id_medical_condition, data):
        try:
            medical_condition = MedicalConditionsService.update_medical_condition(
                id_medical_condition, data, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if not medical_condition:
            return {"error": "Condicion medica no encontrada"}, 404

        return {
            "message": "Condicion medica actualizada",
            "medical_condition": medical_condition.to_dict(),
        }, 200

    @staticmethod
    def delete_medical_condition(id_medical_condition):
        deleted = MedicalConditionsService.delete_medical_condition(id_medical_condition, actor=g.current_user)
        if not deleted:
            return {"error": "Condicion medica no encontrada"}, 404

        return {"message": "Condicion medica eliminada"}, 200

    @staticmethod
    def clear_athlete_medical_conditions(id_athlete):
        deleted_count = MedicalConditionsService.clear_athlete_medical_conditions(id_athlete, actor=g.current_user)
        if deleted_count is None:
            return {"error": "Atleta no encontrado"}, 404

        return {
            "message": "Registro de condiciones medicas eliminado",
            "deleted_count": deleted_count,
            "id_athlete": id_athlete,
        }, 200

    @staticmethod
    def update_athlete_medical_conditions(id_athlete, data):
        try:
            record = MedicalConditionsService.update_athlete_medical_conditions(
                id_athlete, data, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if record is None:
            return {"error": "Atleta no encontrado"}, 404

        return {
            "message": "Registro de condiciones medicas actualizado",
            "record": record,
        }, 200

    @staticmethod
    def list_medical_conditions():
        medical_conditions = MedicalConditionsService.list_medical_conditions(actor=g.current_user)
        return medical_conditions, 200
