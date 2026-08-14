from backend.app.extensions import db

class ProgressionLevel(db.Model):
    __tablename__ = "progression_levels"

    id_progression = db.Column(db.Integer, primary_key=True)

    # Nivel de progresión (ej: "Beginner", "Intermediate", "Advanced")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con ejercicios
    exercises = db.relationship(
        "Exercise",
        back_populates="progression",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<ProgressionLevel {self.name}>"
