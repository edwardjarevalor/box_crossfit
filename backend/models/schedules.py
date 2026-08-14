from backend.app.extensions import db
from .classes import Class
from .coaches import Coach
from .weekdays import Weekday
from .status_classes import StatusClass

class Schedule(db.Model):
    __tablename__ = "schedules"

    id_schedule = db.Column(db.Integer, primary_key=True)

    id_class = db.Column(
        db.Integer,
        db.ForeignKey("classes.id_class"),
        nullable=False
    )

    id_coach = db.Column(
        db.Integer,
        db.ForeignKey("coaches.id_coach"),
        nullable=False
    )

    id_weekday = db.Column(
        db.Integer,
        db.ForeignKey("weekdays.id_weekday"),
        nullable=False
    )

    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_classes.id_status_class"),  # ✔ nombre correcto
        nullable=False
    )

    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    class_ref = db.relationship("Class", backref="schedules")
    coach = db.relationship("Coach", backref="schedules")
    weekday = db.relationship("Weekday", backref="schedules")
    status = db.relationship("StatusClass", backref="schedules")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("start_time") is not None:
            payload["start_time"] = payload["start_time"].isoformat()
        if payload.get("end_time") is not None:
            payload["end_time"] = payload["end_time"].isoformat()
        return payload

    def __repr__(self):
        return f"<Schedule {self.id_schedule}>"
