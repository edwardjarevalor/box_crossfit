from datetime import datetime
from backend.app.extensions import db

class Notification(db.Model):
    __tablename__ = "notifications"

    id_notification = db.Column(db.Integer, primary_key=True)

    # Usuario o atleta que recibe la notificación
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"), nullable=False)

    # Tipo de notificación (ej: pago, membresía, clase, alerta)
    id_type_notification = db.Column(db.Integer, db.ForeignKey("type_notifications.id_type_notification"), nullable=False)

    # Estatus de la notificación (Pendiente / Enviada / Fallida)
    id_status_notification = db.Column(db.Integer, db.ForeignKey("status_notifications.id_status_notification"), nullable=False)

    # Contenido del mensaje
    message = db.Column(db.String(250), nullable=False)

    # Fecha de creación
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Fecha de envío (si aplica)
    sent_at = db.Column(db.DateTime)

    def __repr__(self):
        return f"<Notification {self.id_notification} Athlete={self.id_athlete}>"
