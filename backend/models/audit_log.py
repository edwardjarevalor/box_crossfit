from backend.app.extensions import db
from .users import User

class AuditLogJson(db.Model):
    __tablename__ = "audit_log"

    id_audit = db.Column(db.Integer, primary_key=True)

    # Usuario que realizó la acción
    id_user = db.Column(
        db.Integer,
        db.ForeignKey("users.id_user"),
        nullable=False
    )

    # Acción realizada (ej: "CREATE_MEMBERSHIP", "UPDATE_PAYMENT", "DELETE_RESERVATION")
    action = db.Column(db.String(100), nullable=False)

    # Fecha y hora del evento
    timestamp = db.Column(db.DateTime, nullable=False)

    # Datos del evento en formato JSON
    # Ejemplo:
    # {
    #   "entity": "Membership",
    #   "id": 32,
    #   "changes": { "status": "Active" }
    # }
    data = db.Column(db.JSON, nullable=False)

    user = db.relationship("User", backref="audit_logs")

    def __repr__(self):
        return f"<AuditLog User={self.id_user} Action={self.action}>"
