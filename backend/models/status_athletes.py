from backend.app.extensions import db

class StatusAthlete(db.Model):
    __tablename__ = "status_athletes"

    id_status_athlete = db.Column(db.Integer, primary_key=True)

    # Estatus del atleta (Activo, Inactivo, Moroso, Suspendido, etc.)
    description_status_athlete = db.Column(db.String(50), nullable=False)

    # Relación con atletas
    athletes = db.relationship("Athlete", back_populates="status", lazy=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusAthlete {self.description_status_athlete}>"
