from backend.app.extensions import db

class ClassType(db.Model):
    __tablename__ = "class_types"   # ← CORREGIDO (plural)

    id_class_type = db.Column(db.Integer, primary_key=True)

    # Ejemplos: "CrossFit", "Weightlifting", "Endurance", "Open Box"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    classes = db.relationship(
        "Class",
        back_populates="class_type",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<ClassType {self.name}>"
