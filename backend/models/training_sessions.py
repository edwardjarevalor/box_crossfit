from backend.app.extensions import db

class TrainingSession(db.Model):
    __tablename__ = "training_sessions"

    id_training_session = db.Column(db.Integer, primary_key=True)

    # Relación con WOD
    id_wod = db.Column(
        db.Integer,
        db.ForeignKey("wods.id_wod"),
        nullable=False
    )

    # Relación con Atleta
    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    # Relación con Coach
    id_coach = db.Column(
        db.Integer,
        db.ForeignKey("coaches.id_coach"),
        nullable=False
    )

    # Fecha de la sesión
    date = db.Column(db.Date, nullable=False)

    # Notas opcionales
    notes = db.Column(db.String(255))

    def __repr__(self):
        return f"<TrainingSession {self.id_training_session}>"
