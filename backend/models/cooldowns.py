from backend.app.extensions import db

class Cooldown(db.Model):
    __tablename__ = "cooldowns"

    id_cooldown = db.Column(db.Integer, primary_key=True)

    # Nombre del bloque de vuelta a la calma (ej: "Cooldown general")
    name = db.Column(db.String(100), nullable=False)

    # Estatus del bloque de cooldown
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_cooldowns.id_status"),
        nullable=True
    )

    # Descripción opcional
    description = db.Column(db.String(255))

    # Relación con ejercicios del bloque de cooldown
    cooldown_exercises = db.relationship(
        "CooldownExercise",
        backref="cooldown",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Cooldown {self.name}>"
