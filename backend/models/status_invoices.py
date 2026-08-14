from backend.app.extensions import db

class StatusInvoice(db.Model):
    __tablename__ = "status_invoices"

    id_status = db.Column(db.Integer, primary_key=True)

    # Valores canonicos: No pagada, Pagada
    name_status = db.Column(db.String(50), nullable=False)

    # Relación con facturas
    invoices = db.relationship("Invoice", backref="status_invoice", lazy=True)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<StatusInvoice {self.name_status}>"
