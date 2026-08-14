from backend.app.extensions import db

class StatusWarmup(db.Model):
    __tablename__ = "status_warmups"

    id_status = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con warmups
    warmups = db.relationship("Warmup", backref="status_warmup", lazy=True)

    def __repr__(self):
        return f"<StatusWarmup {self.name_status}>"
