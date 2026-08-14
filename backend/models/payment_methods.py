from backend.app.extensions import db

class PaymentMethod(db.Model):
    __tablename__ = "payment_methods"   # ← CORREGIDO (plural)

    id_payment_method = db.Column(db.Integer, primary_key=True)

    # Ejemplos: "Cash", "Zelle", "Bank Transfer", "Card"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    payments = db.relationship(
        "Payment",
        back_populates="method",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<PaymentMethod {self.name}>"
