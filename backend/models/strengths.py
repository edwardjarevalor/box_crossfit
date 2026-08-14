from backend.app.extensions import db

class Strength(db.Model):
    __tablename__ = "strengths"

    id_strength = db.Column(db.Integer, primary_key=True)

    # Nombre del bloque de fuerza (ej: "Back Squat", "Deadlift", "Bench Press")
    name = db.Column(db.String(100), nullable=False)

    # Estatus del bloque de fuerza
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_strengths.id_status"),
        nullable=True
    )

    # Descripción opcional
    description = db.Column(db.String(255))

    # Relación con ejercicios del bloque de fuerza
    strength_exercises = db.relationship(
        "StrengthExercise",
        backref="strength",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Strength {self.name}>"
