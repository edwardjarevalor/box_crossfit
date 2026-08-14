from backend.app.extensions import db

class ExerciseCategory(db.Model):
    __tablename__ = "exercise_categories"

    id_category = db.Column(db.Integer, primary_key=True)

    # Categoría del ejercicio (ej: "Gimnástico", "Levantamiento", "MetCon")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con ejercicios
    exercises = db.relationship(
        "Exercise",
        back_populates="category",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<ExerciseCategory {self.name}>"
