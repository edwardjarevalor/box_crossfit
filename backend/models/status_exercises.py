from backend.app.extensions import db

class StatusExercise(db.Model):
    __tablename__ = "status_exercises"

    id_status_exercise = db.Column(db.Integer, primary_key=True)

    # Nombre del estatus (ej: Activo, Inactivo)
    description_status_exercise = db.Column(db.String(50), nullable=False)

    # Relación con ejercicios
    exercises = db.relationship("Exercise", backref="status_exercise", lazy=True)

    def __repr__(self):
        return f"<StatusExercise {self.description_status_exercise}>"
