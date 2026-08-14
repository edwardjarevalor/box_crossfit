from backend.app.extensions import db

class StatusCooldown(db.Model):
    __tablename__ = "status_cooldowns"

    id_status = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con cooldowns
    cooldowns = db.relationship("Cooldown", backref="status_cooldown", lazy=True)

    def __repr__(self):
        return f"<StatusCooldown {self.name_status}>"
