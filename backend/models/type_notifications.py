from backend.app.extensions import db

class TypeNotification(db.Model):
    __tablename__ = "type_notifications"

    id_type_notification = db.Column(db.Integer, primary_key=True)

    # Tipo de notificación (ej: "Payment Confirmation", "Reservation Created")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    notifications = db.relationship(
        "NotificationsLog",
        backref="type_notification",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<TypeNotification {self.name}>"
