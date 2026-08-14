from backend.app.extensions import db

class TypeMembership(db.Model):
    __tablename__ = "type_memberships"

    id_type = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255))
    plan_kind = db.Column(db.String(20), nullable=False, default="individual")
    max_members = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        payload["price"] = float(payload["price"] or 0)
        return payload

    def __repr__(self):
        return f"<TypeMembership {self.name}>"
