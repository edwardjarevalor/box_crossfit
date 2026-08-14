from backend.app.extensions import db

class StatusSkill(db.Model):
    __tablename__ = "status_skills"

    id_status = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con skills
    skills = db.relationship("Skill", backref="status_skill", lazy=True)

    def __repr__(self):
        return f"<StatusSkill {self.name_status}>"
