from backend.app.extensions import db
from .payment_methods import PaymentMethod
from .status_payments import StatusPayment
from .memberships import Membership

class Payment(db.Model):
    __tablename__ = "payments"

    id_payment = db.Column(db.Integer, primary_key=True)

    id_membership = db.Column(
        db.Integer,
        db.ForeignKey("memberships.id_membership"),
        nullable=False
    )

    id_payment_method = db.Column(
        db.Integer,
        db.ForeignKey("payment_methods.id_payment_method"),
        nullable=False
    )

    id_status_payment = db.Column(
        db.Integer,
        db.ForeignKey("status_payments.id_status_payment"),
        nullable=False
    )

    id_invoice = db.Column(
        db.Integer,
        db.ForeignKey("invoices.id_invoice"),
        nullable=True
    )

    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    receipt_url = db.Column(db.String(255), nullable=True)

    membership = db.relationship("Membership", backref="payments")
    method = db.relationship("PaymentMethod", back_populates="payments")
    status = db.relationship("StatusPayment", back_populates="payments")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("date") is not None:
            payload["date"] = payload["date"].isoformat()
        return payload

    def __repr__(self):
        return f"<Payment {self.id_payment}>"
