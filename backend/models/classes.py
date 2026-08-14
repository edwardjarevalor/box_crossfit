from backend.app.extensions import db
from .boxes import Box

class Class(db.Model):
    __tablename__ = "classes"

    id_class = db.Column(db.Integer, primary_key=True)

    id_box = db.Column(
        db.Integer,
        db.ForeignKey("boxes.id_box"),
        nullable=False
    )

    id_class_type = db.Column(
        db.Integer,
        db.ForeignKey("class_types.id_class_type"),
        nullable=True
    )

    name = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)

    box = db.relationship("Box", backref="classes")
    class_type = db.relationship("ClassType", back_populates="classes")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Class {self.name}>"
