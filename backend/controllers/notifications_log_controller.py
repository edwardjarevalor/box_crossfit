from backend.services.notifications_log_service import NotificationsLogService


class NotificationsLogController:

    @staticmethod
    def create_notification_log(data):
        try:
            item = NotificationsLogService.create_notification_log(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Notificacion registrada", "notification_log": item.to_dict()}, 201

    @staticmethod
    def get_notification_log(id_notification):
        item = NotificationsLogService.get_notification_log(id_notification)
        if not item:
            return {"error": "Notificacion no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def list_notification_logs(
        id_user=None,
        id_type_notification=None,
        id_status_notification=None,
        timestamp_from=None,
        timestamp_to=None,
    ):
        try:
            items = NotificationsLogService.list_notification_logs(
                id_user=id_user,
                id_type_notification=id_type_notification,
                id_status_notification=id_status_notification,
                timestamp_from=timestamp_from,
                timestamp_to=timestamp_to,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in items], 200
