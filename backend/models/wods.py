from backend.app.extensions import db
from .wod_types import WodType

class Wod(db.Model):
    __tablename__ = "wods"

    id_wod = db.Column(db.Integer, primary_key=True)

    # Nombre del WOD (ej: "Fran", "Murph", "WOD del Día")
    name = db.Column(db.String(100), nullable=False)

    # Descripción general del WOD
    description = db.Column(db.String(255))

    # Tipo de WOD (ej: AMRAP, For Time, EMOM)
    id_wod_type = db.Column(
        db.Integer,
        db.ForeignKey("wod_types.id_wod_type"),
        nullable=False
    )

    wod_type = db.relationship("WodType", back_populates="wods")

    # Relación con ejercicios del WOD
    wod_exercises = db.relationship(
        "WodExercise",
        backref="wod",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Wod {self.name}>"
