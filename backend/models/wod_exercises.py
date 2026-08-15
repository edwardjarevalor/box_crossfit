from backend.app.extensions import db
from .wods import Wod
from .exercises import Exercise

class WodExercise(db.Model):
    __tablename__ = "wod_exercises"

    id_wod_exercise = db.Column(db.Integer, primary_key=True)

    id_wod = db.Column(
        db.Integer,
        db.ForeignKey("wods.id_wod"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    # Prescripción del ejercicio dentro del WOD
    # Ejemplos:
    # - "21-15-9"
    # - "AMRAP 12 min"
    # - "3 rounds: 400m run + 15 pull-ups"
    prescription = db.Column(db.String(150), nullable=False)

    # Campos estructurados de la prescripción
    reps = db.Column(db.Integer, nullable=True)
    rounds = db.Column(db.Integer, nullable=True)
    time = db.Column(db.String(20), nullable=True)
    distance = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)

    exercise = db.relationship("Exercise", backref="wod_links")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<WodExercise Wod={self.id_wod} Exercise={self.id_exercise}>"
