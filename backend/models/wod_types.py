from backend.app.extensions import db

class WodType(db.Model):
    __tablename__ = "wod_types"

    id_wod_type = db.Column(db.Integer, primary_key=True)

    # Tipo de WOD (ej: "AMRAP", "For Time", "EMOM", "Tabata")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con WODs
    wods = db.relationship(
        "Wod",
        back_populates="wod_type",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<WodType {self.name}>"
