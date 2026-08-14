from backend.app.extensions import db
from .users import User
from .type_notifications import TypeNotification
from .status_notifications import StatusNotification

class NotificationsLog(db.Model):
    __tablename__ = "notifications_log"

    id_notification = db.Column(db.Integer, primary_key=True)

    id_user = db.Column(
        db.Integer,
        db.ForeignKey("users.id_user"),
        nullable=False
    )

    id_type_notification = db.Column(
        db.Integer,
        db.ForeignKey("type_notifications.id_type_notification"),
        nullable=False
    )

    id_status_notification = db.Column(
        db.Integer,
        db.ForeignKey("status_notifications.id_status_notification"),
        nullable=False
    )

    # Mensaje enviado
    message = db.Column(db.String(255), nullable=False)

    # Fecha y hora de envío
    timestamp = db.Column(db.DateTime, nullable=False)

    user = db.relationship("User", backref="notifications")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("timestamp") is not None:
            payload["timestamp"] = payload["timestamp"].isoformat()
        return payload
    
    def __repr__(self):
        return (
            f"<NotificationsLog User={self.id_user} "
            f"Type={self.id_type_notification} Status={self.id_status_notification}>"
        )
