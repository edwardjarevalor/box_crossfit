from backend.app.extensions import db
from .payments import Payment
from .status_discounts import StatusDiscount

class PaymentDiscount(db.Model):
    __tablename__ = "payment_discounts"

    id_payment_discount = db.Column(db.Integer, primary_key=True)

    id_payment = db.Column(
        db.Integer,
        db.ForeignKey("payments.id_payment"),
        nullable=False
    )

    id_discount = db.Column(
        db.Integer,
        db.ForeignKey("discounts.id_discount"),
        nullable=True
    )

    id_status_discount = db.Column(
        db.Integer,
        db.ForeignKey("status_discounts.id_status_discount"),
        nullable=False
    )

    percentage = db.Column(db.Float, nullable=False)

    payment = db.relationship("Payment", backref="discounts")
    discount = db.relationship("Discount", back_populates="payment_links")
    status = db.relationship("StatusDiscount", backref="discounts")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<PaymentDiscount {self.percentage}%>"
