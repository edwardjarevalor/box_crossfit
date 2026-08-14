from backend.app.extensions import db

class Weekday(db.Model):
    __tablename__ = "weekdays"

    id_weekday = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False, unique=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Weekday {self.name}>"
