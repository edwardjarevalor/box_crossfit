from backend.app.extensions import db
from .athletes import Athlete

class BodyMeasurement(db.Model):
    __tablename__ = "body_measurements"

    id_measurement = db.Column(db.Integer, primary_key=True)

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    # Fecha de la medición
    date = db.Column(db.Date, nullable=False)

    # Medidas corporales
    weight = db.Column(db.Float)            # kg
    body_fat = db.Column(db.Float)          # %
    muscle_mass = db.Column(db.Float)       # kg

    # Perímetros
    chest = db.Column(db.Float)
    waist = db.Column(db.Float)
    hips = db.Column(db.Float)
    arm = db.Column(db.Float)
    leg = db.Column(db.Float)

    athlete = db.relationship("Athlete", backref="body_measurements")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("date") is not None:
            payload["date"] = payload["date"].isoformat()
        return payload

    def __repr__(self):
        return f"<BodyMeasurement Athlete={self.id_athlete} Date={self.date}>"
