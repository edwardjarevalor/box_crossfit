from backend.app.extensions import db
from .complementary import Complementary
from .exercises import Exercise

class ComplementaryExercise(db.Model):
    __tablename__ = "complementary_exercises"

    id_complementary_exercise = db.Column(db.Integer, primary_key=True)

    id_complementary = db.Column(
        db.Integer,
        db.ForeignKey("complementary.id_complementary"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    # Prescripción del ejercicio (ej: "3 rounds", "12 reps", "45 seconds")
    prescription = db.Column(db.String(100), nullable=False)

    # Campos estructurados de la prescripción
    reps = db.Column(db.Integer, nullable=True)
    rounds = db.Column(db.Integer, nullable=True)
    time = db.Column(db.String(20), nullable=True)
    distance = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)

    exercise = db.relationship("Exercise", backref="complementary_links")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return (
            f"<ComplementaryExercise Complementary={self.id_complementary} "
            f"Exercise={self.id_exercise}>"
        )
