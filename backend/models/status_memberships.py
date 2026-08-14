from backend.app.extensions import db

class StatusMembership(db.Model):
    __tablename__ = "status_memberships"   # ← CORREGIDO (plural)

    id_status_membership = db.Column(db.Integer, primary_key=True)

    # Valores canonicos: "Activa", "Suspendida", "Cancelada"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    memberships = db.relationship(
        "Membership",
        back_populates="status",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusMembership {self.name}>"
