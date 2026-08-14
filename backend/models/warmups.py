from backend.app.extensions import db
from .exercises import Exercise

class Warmup(db.Model):
    __tablename__ = "warmups"

    id_warmup = db.Column(db.Integer, primary_key=True)

    # Nombre del warmup (ej: "General Warmup", "Specific Warmup")
    name = db.Column(db.String(100), nullable=False)

    # Estatus del warmup
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_warmups.id_status"),
        nullable=True
    )

    # Descripción opcional
    description = db.Column(db.String(255))

    # Relación con ejercicios del warmup
    warmup_exercises = db.relationship(
        "WarmupExercise",
        backref="warmup",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Warmup {self.name}>"
