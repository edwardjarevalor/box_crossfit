from backend.models.notifications_log import NotificationsLog
from backend.models.type_notifications import TypeNotification
from backend.models.user_profiles import UserProfile


class CoachNotificationsService:

    @staticmethod
    def _ensure_coach_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_coach is None:
            raise ValueError("El usuario autenticado no tiene perfil de coach")

    @staticmethod
    def list_notifications(id_user, limit=50):
        CoachNotificationsService._ensure_coach_user(id_user)

        rows = (
            NotificationsLog.query.filter_by(id_user=id_user)
            .order_by(NotificationsLog.timestamp.desc(), NotificationsLog.id_notification.desc())
            .limit(limit)
            .all()
        )

        payload = []
        for row in rows:
            item = row.to_dict()
            notification_type = TypeNotification.query.get(row.id_type_notification)
            item["type_name"] = notification_type.name if notification_type else None
            payload.append(item)

        return {
            "count": len(payload),
            "items": payload,
        }
