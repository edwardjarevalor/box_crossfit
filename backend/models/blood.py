from backend.app.extensions import db

class Blood(db.Model):
    __tablename__ = "blood"

    id_blood = db.Column(db.Integer, primary_key=True)

    # Tipo de sangre (O+, O-, A+, A-, B+, B-, AB+, AB-)
    description_blood = db.Column(db.String(10), nullable=False)

    # Relación con atletas
    athletes = db.relationship("Athlete", backref="blood", lazy=True)

    # Relación con coaches
    coaches = db.relationship("Coach", backref="blood", lazy=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Blood {self.description_blood}>"
