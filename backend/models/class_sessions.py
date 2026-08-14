from backend.app.extensions import db
from .schedules import Schedule
from .warmups import Warmup
from .strengths import Strength
from .skills import Skill
from .wods import Wod
from .complementary import Complementary
from .cooldowns import Cooldown

class ClassSession(db.Model):
    """Sesión de clase: agrupa los bloques de entrenamiento (Warm-Up, Skill/Strength,
    WOD, Complementario y Cool Down) asignados a una fecha concreta de un horario
    de clase (Schedule)."""

    __tablename__ = "class_sessions"
    __table_args__ = (
        db.UniqueConstraint("id_schedule", "date", name="uq_class_session_schedule_date"),
    )

    id_class_session = db.Column(db.Integer, primary_key=True)

    id_schedule = db.Column(
        db.Integer,
        db.ForeignKey("schedules.id_schedule"),
        nullable=False
    )

    # Fecha concreta en la que aplica esta sesión (el horario se repite semanalmente,
    # pero el contenido de la sesión cambia día a día)
    date = db.Column(db.Date, nullable=False)

    id_warmup = db.Column(db.Integer, db.ForeignKey("warmups.id_warmup"), nullable=True)
    id_strength = db.Column(db.Integer, db.ForeignKey("strengths.id_strength"), nullable=True)
    id_skill = db.Column(db.Integer, db.ForeignKey("skills.id_skill"), nullable=True)
    id_wod = db.Column(db.Integer, db.ForeignKey("wods.id_wod"), nullable=True)
    id_complementary = db.Column(db.Integer, db.ForeignKey("complementary.id_complementary"), nullable=True)
    id_cooldown = db.Column(db.Integer, db.ForeignKey("cooldowns.id_cooldown"), nullable=True)

    notes = db.Column(db.String(255), nullable=True)

    schedule = db.relationship("Schedule", backref="class_sessions")
    warmup = db.relationship("Warmup")
    strength = db.relationship("Strength")
    skill = db.relationship("Skill")
    wod = db.relationship("Wod")
    complementary = db.relationship("Complementary")
    cooldown = db.relationship("Cooldown")

    def to_dict(self):
        data = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        data["date"] = self.date.isoformat() if self.date else None
        return data

    def __repr__(self):
        return f"<ClassSession Schedule={self.id_schedule} Date={self.date}>"
