from backend.app.extensions import db
from .athletes import Athlete
from .coaches import Coach

class AthleteNote(db.Model):
    __tablename__ = "athlete_notes"

    id_note = db.Column(db.Integer, primary_key=True)

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    id_coach = db.Column(
        db.Integer,
        db.ForeignKey("coaches.id_coach"),
        nullable=False
    )

    # Fecha de la nota
    date = db.Column(db.Date, nullable=False)

    # Contenido de la nota (ej: "Needs to improve mobility", "Avoid heavy squats")
    note = db.Column(db.String(255), nullable=False)

    athlete = db.relationship("Athlete", backref="notes")
    coach = db.relationship("Coach", backref="notes")

    def __repr__(self):
        return f"<AthleteNote Athlete={self.id_athlete} Coach={self.id_coach}>"
