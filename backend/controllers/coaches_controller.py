from flask import g

from backend.services.coaches_service import CoachesService


class CoachesController:

    @staticmethod
    def create_coach(data):
        try:
            coach = CoachesService.create_coach(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Coach creado", "coach": coach.to_dict()}, 201

    @staticmethod
    def get_coach(id_coach):
        coach = CoachesService.get_coach(id_coach, actor=g.current_user)
        if not coach:
            return {"error": "Coach no encontrado"}, 404

        return coach.to_dict(), 200

    @staticmethod
    def update_coach(id_coach, data):
        try:
            coach = CoachesService.update_coach(id_coach, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not coach:
            return {"error": "Coach no encontrado"}, 404

        return {"message": "Coach actualizado", "coach": coach.to_dict()}, 200

    @staticmethod
    def delete_coach(id_coach):
        deleted = CoachesService.delete_coach(id_coach, actor=g.current_user)
        if not deleted:
            return {"error": "Coach no encontrado"}, 404

        return {"message": "Coach eliminado"}, 200

    @staticmethod
    def list_coaches():
        coaches = CoachesService.list_coaches(actor=g.current_user)
        return [coach.to_dict() for coach in coaches], 200
