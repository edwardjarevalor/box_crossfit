from backend.app.extensions import db
from .exercise_categories import ExerciseCategory
from .exercise_types import ExerciseType
from .movement_pattern import MovementPattern
from .progression_levels import ProgressionLevel

class Exercise(db.Model):
    __tablename__ = "exercises"

    id_exercise = db.Column(db.Integer, primary_key=True)

    # Información del ejercicio
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))

    # Categoría del ejercicio (ej: Gimnástico, Levantamiento, MetCon)
    id_category = db.Column(
        db.Integer,
        db.ForeignKey("exercise_categories.id_category"),
        nullable=False
    )

    # Tipo de ejercicio (ej: Fuerza, Técnica, Cardio)
    id_type = db.Column(
        db.Integer,
        db.ForeignKey("exercise_types.id_type"),
        nullable=False
    )

    # Patrón de movimiento (ej: Squat, Hinge, Push, Pull)
    id_pattern = db.Column(
        db.Integer,
        db.ForeignKey("movement_pattern.id_pattern"),
        nullable=False
    )

    # Nivel de progresión (ej: Básico, Intermedio, Avanzado)
    id_progression = db.Column(
        db.Integer,
        db.ForeignKey("progression_levels.id_progression"),
        nullable=False
    )

    # Estatus del ejercicio
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_exercises.id_status_exercise"),
        nullable=True
    )

    # Relaciones ORM
    category = db.relationship("ExerciseCategory", back_populates="exercises")
    type = db.relationship("ExerciseType", back_populates="exercises")
    pattern = db.relationship("MovementPattern", back_populates="exercises")
    progression = db.relationship("ProgressionLevel", back_populates="exercises")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Exercise {self.name}>"
