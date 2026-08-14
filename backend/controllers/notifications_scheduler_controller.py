from backend.services.notifications_scheduler_service import NotificationsSchedulerService


class NotificationsSchedulerController:

    @staticmethod
    def run_scheduler(data):
        payload = data or {}

        id_box = payload.get("id_box")
        if id_box in (None, ""):
            parsed_id_box = None
        else:
            try:
                parsed_id_box = int(id_box)
            except ValueError:
                return {"error": "id_box debe ser entero"}, 400

        days_membership = payload.get("days_membership", 3)
        delinquency_days = payload.get("delinquency_days", 5)

        try:
            days_membership = int(days_membership)
            delinquency_days = int(delinquency_days)
        except ValueError:
            return {"error": "days_membership y delinquency_days deben ser enteros"}, 400

        if days_membership < 0 or delinquency_days < 0:
            return {"error": "days_membership y delinquency_days no pueden ser negativos"}, 400

        try:
            result = NotificationsSchedulerService.run_scheduler(
                id_box=parsed_id_box,
                days_membership=days_membership,
                delinquency_days=delinquency_days,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Scheduler ejecutado", "result": result}, 200
