from flask import g

from backend.services.medical_evaluations_service import MedicalEvaluationsService


class MedicalEvaluationsController:

    @staticmethod
    def create_medical_evaluation(data):
        try:
            medical_evaluation = MedicalEvaluationsService.create_medical_evaluation(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {
            "message": "Evaluacion medica creada",
            "medical_evaluation": medical_evaluation.to_dict(),
        }, 201

    @staticmethod
    def get_medical_evaluation(id_medical_evaluation):
        medical_evaluation = MedicalEvaluationsService.get_medical_evaluation(id_medical_evaluation, actor=g.current_user)
        if not medical_evaluation:
            return {"error": "Evaluacion medica no encontrada"}, 404

        return medical_evaluation.to_dict(), 200

    @staticmethod
    def update_medical_evaluation(id_medical_evaluation, data):
        try:
            medical_evaluation = MedicalEvaluationsService.update_medical_evaluation(
                id_medical_evaluation, data, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if not medical_evaluation:
            return {"error": "Evaluacion medica no encontrada"}, 404

        return {
            "message": "Evaluacion medica actualizada",
            "medical_evaluation": medical_evaluation.to_dict(),
        }, 200

    @staticmethod
    def delete_medical_evaluation(id_medical_evaluation):
        deleted = MedicalEvaluationsService.delete_medical_evaluation(id_medical_evaluation, actor=g.current_user)
        if not deleted:
            return {"error": "Evaluacion medica no encontrada"}, 404

        return {"message": "Evaluacion medica eliminada"}, 200

    @staticmethod
    def list_medical_evaluations():
        medical_evaluations = MedicalEvaluationsService.list_medical_evaluations(actor=g.current_user)
        return [item.to_dict() for item in medical_evaluations], 200
