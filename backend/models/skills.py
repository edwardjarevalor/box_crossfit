from backend.app.extensions import db

class Skill(db.Model):
    __tablename__ = "skills"

    id_skill = db.Column(db.Integer, primary_key=True)

    # Nombre del bloque de habilidad (ej: "Handstand Walk", "Double Unders")
    name = db.Column(db.String(100), nullable=False)

    # Estatus del bloque de habilidad
    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_skills.id_status"),
        nullable=True
    )

    # Descripción opcional
    description = db.Column(db.String(255))

    # Relación con ejercicios del bloque de habilidad
    skill_exercises = db.relationship(
        "SkillExercise",
        backref="skill",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Skill {self.name}>"
