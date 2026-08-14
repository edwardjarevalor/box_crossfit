from backend.app.extensions import db
from .status_athletes import StatusAthlete

class Athlete(db.Model):
    __tablename__ = "athletes"

    id_athlete = db.Column(db.Integer, primary_key=True)

    # Relación con el estatus del atleta
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_athletes.id_status_athlete"),
        nullable=False
    )

    # Catálogo de tipo de sangre
    id_blood = db.Column(
        db.Integer,
        db.ForeignKey("blood.id_blood"),
        nullable=True
    )

    # Box al que pertenece el atleta (aislamiento multi-tenant)
    id_box = db.Column(
        db.Integer,
        db.ForeignKey("boxes.id_box"),
        nullable=True
    )

    # Datos personales
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    cedula = db.Column(db.String(30), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    photo_url = db.Column(db.String(255))
    birthdate = db.Column(db.Date)

    # Datos físicos
    height = db.Column(db.Float)   # en cm
    weight = db.Column(db.Float)   # en kg

    # Relación ORM
    status = db.relationship("StatusAthlete", back_populates="athletes")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Athlete {self.first_name} {self.last_name}>"
