from backend.app.extensions import db

class StatusNotification(db.Model):
    __tablename__ = "status_notifications"

    id_status_notification = db.Column(db.Integer, primary_key=True)

    # Ejemplos:
    # - "Pending"
    # - "Sent"
    # - "Delivered"
    # - "Failed"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    notifications = db.relationship(
        "NotificationsLog",
        backref="status_notification",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusNotification {self.name}>"
