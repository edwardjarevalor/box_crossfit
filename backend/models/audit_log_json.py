from datetime import datetime
from backend.app.extensions import db

class AuditLogJson(db.Model):
    __tablename__ = "audit_log_json"

    id_audit = db.Column(db.Integer, primary_key=True)

    # Tabla afectada
    table_name = db.Column(db.String(100), nullable=False)

    # ID del registro afectado
    record_id = db.Column(db.Integer, nullable=False)

    # Tipo de acción (INSERT, UPDATE, DELETE)
    action_type = db.Column(db.String(20), nullable=False)

    # Usuario que realizó el cambio
    changed_by = db.Column(db.Integer, db.ForeignKey("users.id_user"), nullable=False)

    # Fecha del cambio
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Box del sistema
    id_box = db.Column(db.Integer, db.ForeignKey("boxes.id_box"), nullable=False)

    # Valores anteriores
    json_old = db.Column(db.JSON)

    # Valores nuevos
    json_new = db.Column(db.JSON)

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("changed_at") is not None:
            payload["changed_at"] = payload["changed_at"].isoformat()
        return payload

    def __repr__(self):
        return f"<AuditLog {self.table_name} #{self.record_id}>"
