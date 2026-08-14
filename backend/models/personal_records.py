from backend.app.extensions import db
from .athletes import Athlete
from .exercises import Exercise
from .pr_types import PrType

class PersonalRecord(db.Model):
    __tablename__ = "personal_records"

    id_pr = db.Column(db.Integer, primary_key=True)

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    id_exercise = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id_exercise"),
        nullable=False
    )

    id_pr_type = db.Column(
        db.Integer,
        db.ForeignKey("pr_types.id_pr_type"),
        nullable=False
    )

    # Valor del PR (ej: 120kg, 7:32, 50 reps)
    value = db.Column(db.String(50), nullable=False)

    # Fecha del PR
    date = db.Column(db.Date, nullable=False)

    athlete = db.relationship("Athlete", backref="personal_records")
    exercise = db.relationship("Exercise", backref="personal_records")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("date") is not None:
            payload["date"] = payload["date"].isoformat()
        return payload

    def __repr__(self):
        return (
            f"<PersonalRecord Athlete={self.id_athlete} "
            f"Exercise={self.id_exercise} Value={self.value}>"
        )
