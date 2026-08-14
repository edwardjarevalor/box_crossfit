from backend.app.extensions import db

class StatusStrength(db.Model):
    __tablename__ = "status_strengths"

    id_status = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con strengths
    strengths = db.relationship("Strength", backref="status_strength", lazy=True)

    def __repr__(self):
        return f"<StatusStrength {self.name_status}>"
