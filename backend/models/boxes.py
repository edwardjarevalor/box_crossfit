from backend.app.extensions import db

class Box(db.Model):
    __tablename__ = "boxes"

    id_box = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    # CORRECCIÓN AQUÍ
    id_status = db.Column(db.Integer, db.ForeignKey("box_status.id_box_status"))

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Box {self.name}>"
