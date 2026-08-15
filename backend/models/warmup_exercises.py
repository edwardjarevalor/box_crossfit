from backend.app.extensions import db
from .warmups import Warmup
from .exercises import Exercise

class WarmupExercise(db.Model):
    __tablename__ = "warmup_exercises"

    id_warmup_exercise = db.Column(db.Integer, primary_key=True)

    id_warmup = db.Column(
        db.Integer,
        db.ForeignKey("warmups.id_warmup"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    # Repeticiones o tiempo (ej: "3 rounds", "30 seconds")
    prescription = db.Column(db.String(100), nullable=False)

    # Campos estructurados de la prescripción
    reps = db.Column(db.Integer, nullable=True)
    rounds = db.Column(db.Integer, nullable=True)
    time = db.Column(db.String(20), nullable=True)
    distance = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)

    exercise = db.relationship("Exercise", backref="warmup_links")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<WarmupExercise Warmup={self.id_warmup} Exercise={self.id_exercise}>"
