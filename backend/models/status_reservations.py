from backend.app.extensions import db

class StatusReservation(db.Model):
    __tablename__ = "status_reservations"   # ← CORREGIDO (plural)

    id_status_reservation = db.Column(db.Integer, primary_key=True)

    # Ejemplos: "Reserved", "Cancelled", "Completed"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    reservations = db.relationship(
        "Reservation",
        back_populates="status",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusReservation {self.name}>"
