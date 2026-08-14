from backend.app.extensions import db

class StatusClass(db.Model):
    __tablename__ = "status_classes"

    id_status_class = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(100), nullable=False, unique=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusClass {self.description}>"
