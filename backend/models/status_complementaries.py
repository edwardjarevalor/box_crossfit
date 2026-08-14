from backend.app.extensions import db

class StatusComplementary(db.Model):
    __tablename__ = "status_complementaries"

    id_status = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con complementaries
    complementaries = db.relationship("Complementary", backref="status_complementary", lazy=True)

    def __repr__(self):
        return f"<StatusComplementary {self.name_status}>"
