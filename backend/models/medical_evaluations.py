from backend.app.extensions import db

class MedicalEvaluation(db.Model):
    __tablename__ = "medical_evaluations"

    id_medical_evaluation = db.Column(db.Integer, primary_key=True)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    evaluator = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.String(255))

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<MedicalEvaluation {self.id_medical_evaluation}>"
