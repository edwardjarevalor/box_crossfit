from backend.app.extensions import db

class Discount(db.Model):
    __tablename__ = "discounts"

    id_discount = db.Column(db.Integer, primary_key=True)

    # Box que define el descuento
    id_box = db.Column(db.Integer, db.ForeignKey("boxes.id_box"), nullable=False)

    # Nombre del descuento (ej: Estudiante, Promoción, Corporativo)
    name_discount = db.Column(db.String(100), nullable=False)

    # Tipo de descuento: porcentaje o monto fijo
    percentage = db.Column(db.Numeric(5, 2))   # Ej: 10.00 = 10%
    amount = db.Column(db.Numeric(10, 2))      # Ej: 5.00 = $5 de descuento

    # Regla de aplicacion y vigencia
    application_rule = db.Column(db.String(50), default="all")
    valid_from = db.Column(db.Date, nullable=True)
    valid_until = db.Column(db.Date, nullable=True)
    min_payment_amount = db.Column(db.Numeric(10, 2), nullable=True)

    # Estatus del descuento (Activo / Inactivo)
    id_status_discount = db.Column(db.Integer, db.ForeignKey("status_discounts.id_status_discount"), nullable=False)

    # Relación con la tabla puente payment_discounts
    payment_links = db.relationship("PaymentDiscount", back_populates="discount", lazy=True)

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        for field in ("percentage", "amount", "min_payment_amount"):
            if payload.get(field) is not None:
                payload[field] = float(payload[field])
        for field in ("valid_from", "valid_until"):
            if payload.get(field) is not None:
                payload[field] = payload[field].isoformat()
        return payload

    def __repr__(self):
        return f"<Discount {self.name_discount}>"
