from backend.app.extensions import db

class MedicalRisk(db.Model):
    __tablename__ = "medical_risks"

    id_medical_risk = db.Column(db.Integer, primary_key=True)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    description = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f"<MedicalRisk {self.description}>"
