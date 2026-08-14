from backend.app.extensions import db

class PrType(db.Model):
    __tablename__ = "pr_types"

    id_pr_type = db.Column(db.Integer, primary_key=True)

    # Tipo de PR (ej: "Load", "Time", "Distance", "Reps")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con PRs
    personal_records = db.relationship(
        "PersonalRecord",
        backref="pr_type",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<PrType {self.name}>"
