from backend.app.extensions import db
from .athletes import Athlete
from .classes import Class
from .schedules import Schedule
from .status_reservations import StatusReservation

class Reservation(db.Model):
    __tablename__ = "reservations"

    id_reservation = db.Column(db.Integer, primary_key=True)

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    id_class = db.Column(
        db.Integer,
        db.ForeignKey("classes.id_class"),
        nullable=False
    )

    id_schedule = db.Column(
        db.Integer,
        db.ForeignKey("schedules.id_schedule"),
        nullable=False
    )

    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_reservations.id_status_reservation"),  # ✔ CORREGIDO
        nullable=False
    )

    reservation_date = db.Column(db.Date, nullable=False)

    athlete = db.relationship("Athlete", backref="reservations")
    class_ref = db.relationship("Class", backref="reservations")
    schedule = db.relationship("Schedule", backref="reservations")
    status = db.relationship("StatusReservation", back_populates="reservations")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("reservation_date") is not None:
            payload["reservation_date"] = payload["reservation_date"].isoformat()
        return payload

    def __repr__(self):
        return f"<Reservation {self.id_reservation}>"
