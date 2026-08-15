from backend.app.extensions import db

class MedicalEvaluation(db.Model):
    __tablename__ = "medical_evaluations"

    id_medical_evaluation = db.Column(db.Integer, primary_key=True)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    evaluation_date = db.Column(db.Date, nullable=False)
    evaluator = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.String(255))

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("evaluation_date") is not None:
            payload["evaluation_date"] = payload["evaluation_date"].isoformat()
        return payload

    def __repr__(self):
        return f"<MedicalEvaluation {self.id_medical_evaluation}>"
