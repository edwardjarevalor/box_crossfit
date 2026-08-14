from flask import g

from backend.services.coach_athlete_insights_service import CoachAthleteInsightsService


class CoachAthleteInsightsController:

    @staticmethod
    def class_athletes(id_class):
        try:
            payload = CoachAthleteInsightsService.class_athletes(g.current_user.id_user, id_class)
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200

    @staticmethod
    def athlete_details(id_athlete):
        try:
            payload = CoachAthleteInsightsService.athlete_details(g.current_user.id_user, id_athlete)
        except ValueError as error:
            return {"error": str(error)}, 400

        if payload is None:
            return {"error": "Atleta no encontrado"}, 404

        return payload, 200
