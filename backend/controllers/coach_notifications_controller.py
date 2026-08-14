from flask import g

from backend.services.coach_notifications_service import CoachNotificationsService


class CoachNotificationsController:

    @staticmethod
    def list_notifications(limit=50):
        try:
            payload = CoachNotificationsService.list_notifications(g.current_user.id_user, limit=limit)
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200
