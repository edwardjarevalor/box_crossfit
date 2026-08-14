from backend.app.extensions import db

class MedicalRestriction(db.Model):
    __tablename__ = "medical_restrictions"

    id_medical_restriction = db.Column(db.Integer, primary_key=True)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    description = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f"<MedicalRestriction {self.description}>"
