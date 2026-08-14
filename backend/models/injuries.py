from backend.app.extensions import db
from .athletes import Athlete

class Injury(db.Model):
    __tablename__ = "injuries"

    id_injury = db.Column(db.Integer, primary_key=True)

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    # Fecha en la que ocurrió la lesión
    date = db.Column(db.Date, nullable=False)

    # Tipo de lesión (ej: "Shoulder Strain", "Knee Pain", "Lower Back Tightness")
    type = db.Column(db.String(100), nullable=False)

    # Descripción detallada
    description = db.Column(db.String(255))

    # Estado de la lesión (ej: "Active", "Recovering", "Resolved")
    status = db.Column(db.String(50), nullable=False)

    athlete = db.relationship("Athlete", backref="injuries")

    def __repr__(self):
        return f"<Injury Athlete={self.id_athlete} Type={self.type} Status={self.status}>"
