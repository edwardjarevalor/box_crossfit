from backend.app.extensions import db
from .block_types import BlockType
from .status_planning import StatusPlanning

class PlanningControl(db.Model):
    __tablename__ = "planning_control"

    id_planning = db.Column(db.Integer, primary_key=True)

    # Fecha del día planificado
    date = db.Column(db.Date, nullable=False)

    # Tipo de bloque (Warmup, Strength, Skill, WOD, Complementary)
    id_block_type = db.Column(
        db.Integer,
        db.ForeignKey("block_types.id_block_type"),
        nullable=False
    )

    # Estado del bloque (Pending, Approved, Published)
    id_status_planning = db.Column(
        db.Integer,
        db.ForeignKey("status_planning.id_status_planning"),
        nullable=False
    )

    # ID del bloque asociado (Warmup, Strength, Skill, WOD, Complementary)
    # Este campo es flexible: depende del tipo de bloque
    id_block_reference = db.Column(db.Integer, nullable=False)

    # Notas del coach o administrador
    notes = db.Column(db.String(255))

    # Reglas de validacion del motor de planificacion
    expected_pattern_id = db.Column(
        db.Integer,
        db.ForeignKey("movement_pattern.id_pattern"),
        nullable=True
    )
    expected_category_id = db.Column(
        db.Integer,
        db.ForeignKey("exercise_categories.id_category"),
        nullable=True
    )
    min_progression_id = db.Column(
        db.Integer,
        db.ForeignKey("progression_levels.id_progression"),
        nullable=True
    )
    max_progression_id = db.Column(
        db.Integer,
        db.ForeignKey("progression_levels.id_progression"),
        nullable=True
    )
    max_exercises = db.Column(db.Integer, nullable=True)

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("date") is not None:
            payload["date"] = payload["date"].isoformat()
        return payload

    def __repr__(self):
        return (
            f"<PlanningControl Date={self.date} "
            f"BlockType={self.id_block_type} "
            f"Reference={self.id_block_reference}>"
        )
