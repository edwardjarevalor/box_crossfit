from datetime import datetime
from backend.app.extensions import db

class Invoice(db.Model):
    __tablename__ = "invoices"

    id_invoice = db.Column(db.Integer, primary_key=True)

    invoice_number = db.Column(db.String(32), nullable=True, unique=True)

    # Atleta dueño de la factura
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"), nullable=False)

    # Membresía facturada
    id_membership = db.Column(db.Integer, db.ForeignKey("memberships.id_membership"), nullable=False)

    # Monto total de la factura
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    subtotal_amount = db.Column(db.Numeric(10, 2), nullable=True)
    discount_amount = db.Column(db.Numeric(10, 2), nullable=True, default=0)
    discount_description = db.Column(db.String(255), nullable=True)

    # Estatus de la factura: No pagada o Pagada
    id_status_invoice = db.Column(db.Integer, db.ForeignKey("status_invoices.id_status"), nullable=False)

    # Fechas de ciclo de vida
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    period_start = db.Column(db.Date, nullable=True)
    period_end = db.Column(db.Date, nullable=True)

    # Relación con pagos
    payments = db.relationship("Payment", backref="invoice", lazy=True)

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if payload.get("total_amount") is not None:
            payload["total_amount"] = float(payload["total_amount"])
        for field in ("subtotal_amount", "discount_amount"):
            if payload.get(field) is not None:
                payload[field] = float(payload[field])
        if payload.get("issue_date") is not None:
            payload["issue_date"] = payload["issue_date"].isoformat()
        if payload.get("due_date") is not None:
            payload["due_date"] = payload["due_date"].isoformat()
        for field in ("period_start", "period_end"):
            if payload.get(field) is not None:
                payload[field] = payload[field].isoformat()
        return payload

    def __repr__(self):
        return f"<Invoice {self.id_invoice} Total={self.total_amount}>"
