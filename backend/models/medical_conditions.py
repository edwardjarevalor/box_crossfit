from backend.app.extensions import db

class MedicalCondition(db.Model):
    __tablename__ = "medical_conditions"

    id_medical_condition = db.Column(db.Integer, primary_key=True)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    id_condition = db.Column(db.Integer, db.ForeignKey("catalog_conditions.id_condition"))
    notes = db.Column(db.String(255))

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<MedicalCondition {self.id_medical_condition}>"
