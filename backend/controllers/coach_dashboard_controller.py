from flask import g

from backend.services.coach_dashboard_service import CoachDashboardService


class CoachDashboardController:

    @staticmethod
    def dashboard_summary(date_value=None):
        try:
            payload = CoachDashboardService.dashboard_summary(
                id_user=g.current_user.id_user,
                target_date=date_value,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200

    @staticmethod
    def my_classes(mode="day", date_value=None):
        try:
            payload = CoachDashboardService.my_classes(
                id_user=g.current_user.id_user,
                mode=mode,
                target_date=date_value,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200

    @staticmethod
    def class_tools(date_value=None):
        try:
            payload = CoachDashboardService.class_tools(
                id_user=g.current_user.id_user,
                target_date=date_value,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200
