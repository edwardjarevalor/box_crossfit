from backend.app.extensions import db
from .strengths import Strength
from .exercises import Exercise

class StrengthExercise(db.Model):
    __tablename__ = "strength_exercises"

    id_strength_exercise = db.Column(db.Integer, primary_key=True)

    id_strength = db.Column(
        db.Integer,
        db.ForeignKey("strengths.id_strength"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    # Prescripción del ejercicio (ej: "5x5", "3x3 @ 80%", "Heavy Single")
    prescription = db.Column(db.String(100), nullable=False)

    # Campos estructurados de la prescripción
    reps = db.Column(db.Integer, nullable=True)
    rounds = db.Column(db.Integer, nullable=True)
    time = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)

    exercise = db.relationship("Exercise", backref="strength_links")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StrengthExercise Strength={self.id_strength} Exercise={self.id_exercise}>"
