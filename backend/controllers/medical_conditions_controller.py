from flask import g

from backend.services.medical_conditions_service import MedicalConditionsService


class MedicalConditionsController:

    @staticmethod
    def create_medical_condition(data):
        try:
            medical_condition = MedicalConditionsService.create_medical_condition(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {
            "message": "Condicion medica creada",
            "medical_condition": medical_condition.to_dict(),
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
    def list_medical_conditions():
        medical_conditions = MedicalConditionsService.list_medical_conditions(actor=g.current_user)
        return [item.to_dict() for item in medical_conditions], 200
