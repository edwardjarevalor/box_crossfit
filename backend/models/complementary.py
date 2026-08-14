from backend.app.extensions import db

class Complementary(db.Model):
    __tablename__ = "complementary"

    id_complementary = db.Column(db.Integer, primary_key=True)

    # Nombre del bloque complementario (ej: "Core Work", "Mobility", "Accessory Work")
    name = db.Column(db.String(100), nullable=False)

    # Estatus del bloque complementario
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_complementaries.id_status"),
        nullable=True
    )

    # Descripción opcional
    description = db.Column(db.String(255))

    # Relación con ejercicios complementarios
    complementary_exercises = db.relationship(
        "ComplementaryExercise",
        backref="complementary",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Complementary {self.name}>"
