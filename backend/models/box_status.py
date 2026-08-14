from backend.app.extensions import db

class BoxStatus(db.Model):
    __tablename__ = "box_status"

    id_box_status = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<BoxStatus {self.description}>"
