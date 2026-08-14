from backend.app.extensions import db

class MovementPattern(db.Model):
    __tablename__ = "movement_pattern"

    id_pattern = db.Column(db.Integer, primary_key=True)

    # Patrón de movimiento (ej: "Squat", "Hinge", "Push", "Pull", "Carry")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con ejercicios
    exercises = db.relationship(
        "Exercise",
        back_populates="pattern",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<MovementPattern {self.name}>"
