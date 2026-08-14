from backend.app.extensions import db

class ExerciseType(db.Model):
    __tablename__ = "exercise_types"

    id_type = db.Column(db.Integer, primary_key=True)

    # Tipo de ejercicio (ej: "Strength", "Skill", "Cardio", "Mobility")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con ejercicios
    exercises = db.relationship(
        "Exercise",
        back_populates="type",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<ExerciseType {self.name}>"
