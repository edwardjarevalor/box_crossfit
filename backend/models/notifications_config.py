from backend.app.extensions import db
from .boxes import Box

class NotificationsConfig(db.Model):
    __tablename__ = "notifications_config"

    id_config = db.Column(db.Integer, primary_key=True)

    id_box = db.Column(
        db.Integer,
        db.ForeignKey("boxes.id_box"),
        nullable=False
    )

    # Frecuencia de notificaciones automáticas (en horas)
    frequency_hours = db.Column(db.Integer, nullable=False)

    # Activación/desactivación del motor de notificaciones
    enabled = db.Column(db.Boolean, default=True)

    box = db.relationship("Box", backref="notifications_config")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<NotificationsConfig Box={self.id_box} Enabled={self.enabled}>"
