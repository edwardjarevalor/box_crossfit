from datetime import datetime

from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.notifications_log import NotificationsLog


class NotificationsLogService:

    @staticmethod
    def _parse_datetime(value, field_name):
        if value in (None, ""):
            return None

        if isinstance(value, datetime):
            return value

        raw = str(value).strip()
        try:
            return datetime.fromisoformat(raw)
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato ISO datetime")

    @staticmethod
    def create_notification_log(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de notificacion")

        required_fields = ["id_user", "id_type_notification", "id_status_notification", "message"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        timestamp = NotificationsLogService._parse_datetime(data.get("timestamp"), "timestamp")
        if timestamp is None:
            timestamp = datetime.utcnow()

        item = NotificationsLog(
            id_user=data.get("id_user"),
            id_type_notification=data.get("id_type_notification"),
            id_status_notification=data.get("id_status_notification"),
            message=str(data.get("message")).strip(),
            timestamp=timestamp,
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear notificacion: valida usuario, tipo y estatus")

        return item

    @staticmethod
    def get_notification_log(id_notification):
        return NotificationsLog.query.get(id_notification)

    @staticmethod
    def list_notification_logs(
        id_user=None,
        id_type_notification=None,
        id_status_notification=None,
        timestamp_from=None,
        timestamp_to=None,
    ):
        query = NotificationsLog.query

        if id_user is not None:
            query = query.filter_by(id_user=id_user)
        if id_type_notification is not None:
            query = query.filter_by(id_type_notification=id_type_notification)
        if id_status_notification is not None:
            query = query.filter_by(id_status_notification=id_status_notification)

        dt_from = NotificationsLogService._parse_datetime(timestamp_from, "timestamp_from")
        dt_to = NotificationsLogService._parse_datetime(timestamp_to, "timestamp_to")

        if dt_from is not None and dt_to is not None:
            query = query.filter(and_(NotificationsLog.timestamp >= dt_from, NotificationsLog.timestamp <= dt_to))
        elif dt_from is not None:
            query = query.filter(NotificationsLog.timestamp >= dt_from)
        elif dt_to is not None:
            query = query.filter(NotificationsLog.timestamp <= dt_to)

        return query.order_by(NotificationsLog.timestamp.desc(), NotificationsLog.id_notification.desc()).all()
