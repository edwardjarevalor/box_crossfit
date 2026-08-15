from backend.app.extensions import db
from .cooldowns import Cooldown
from .exercises import Exercise

class CooldownExercise(db.Model):
    __tablename__ = "cooldown_exercises"

    id_cooldown_exercise = db.Column(db.Integer, primary_key=True)

    id_cooldown = db.Column(
        db.Integer,
        db.ForeignKey("cooldowns.id_cooldown"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    # Prescripción del ejercicio (ej: "2 minutos", "Estiramiento suave")
    prescription = db.Column(db.String(100), nullable=False)

    # Campos estructurados de la prescripción
    reps = db.Column(db.Integer, nullable=True)
    rounds = db.Column(db.Integer, nullable=True)
    time = db.Column(db.String(20), nullable=True)
    distance = db.Column(db.String(20), nullable=True)
    weight = db.Column(db.String(20), nullable=True)

    exercise = db.relationship("Exercise", backref="cooldown_links")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<CooldownExercise Cooldown={self.id_cooldown} Exercise={self.id_exercise}>"
