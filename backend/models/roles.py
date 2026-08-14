from backend.app.extensions import db

class Role(db.Model):
    __tablename__ = "roles"

    id_role = db.Column(db.Integer, primary_key=True)

    # Unicos 4 roles validos: "Root", "Admin", "Coach", "Atleta"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    users = db.relationship(
        "User",
        backref="role",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<Role {self.name}>"
