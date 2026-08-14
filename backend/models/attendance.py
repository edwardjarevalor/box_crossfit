from datetime import datetime
from backend.app.extensions import db
from .reservations import Reservation

class Attendance(db.Model):
    __tablename__ = "attendance"

    id_attendance = db.Column(db.Integer, primary_key=True)

    # Atleta que asistió
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"), nullable=False)

    # Clase a la que asistió
    id_class = db.Column(db.Integer, db.ForeignKey("classes.id_class"), nullable=False)

    # Horario asociado
    id_schedule = db.Column(db.Integer, db.ForeignKey("schedules.id_schedule"), nullable=False)

    # Reserva desde la cual se registró la asistencia administrativa
    id_reservation = db.Column(
        db.Integer,
        db.ForeignKey("reservations.id_reservation"),
        nullable=True,
    )

    # Box donde se registró la asistencia
    id_box = db.Column(db.Integer, db.ForeignKey("boxes.id_box"), nullable=False)

    # Momento del registro
    registration_time = db.Column(db.DateTime, default=datetime.utcnow)

    # Control explicito de presencia/ausencia para flujo del coach
    attended = db.Column(db.Boolean, nullable=False, default=True)
    absence_note = db.Column(db.String(255), nullable=True)

    reservation = db.relationship("Reservation", backref="attendance_records")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("registration_time") is not None:
            payload["registration_time"] = payload["registration_time"].isoformat()
        return payload

    def __repr__(self):
        return f"<Attendance {self.id_attendance}>"
