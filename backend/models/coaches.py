from backend.app.extensions import db
from .status_coaches import StatusCoach

class Coach(db.Model):
    __tablename__ = "coaches"

    id_coach = db.Column(db.Integer, primary_key=True)

    # ForeignKey CORRECTO
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_coaches.id_status_coach"),
        nullable=False
    )

    # Catálogo de tipo de sangre
    id_blood = db.Column(
        db.Integer,
        db.ForeignKey("blood.id_blood"),
        nullable=True
    )

    # Box al que pertenece el coach (aislamiento multi-tenant)
    id_box = db.Column(
        db.Integer,
        db.ForeignKey("boxes.id_box"),
        nullable=True
    )

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    cedula = db.Column(db.String(30), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    birthdate = db.Column(db.Date)

    # Relación ORM
    status = db.relationship("StatusCoach", backref="coaches")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}

        # Normaliza fecha de nacimiento a YYYY-MM-DD para evitar mostrar hora en frontend.
        birthdate = payload.get("birthdate")
        if birthdate is not None:
            if hasattr(birthdate, "isoformat"):
                payload["birthdate"] = birthdate.isoformat()
            else:
                raw = str(birthdate)
                if "T" in raw:
                    payload["birthdate"] = raw.split("T", 1)[0]
                elif " " in raw:
                    payload["birthdate"] = raw.split(" ", 1)[0]
                else:
                    payload["birthdate"] = raw

        return payload

    def __repr__(self):
        return f"<Coach {self.first_name} {self.last_name}>"
