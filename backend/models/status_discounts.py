from backend.app.extensions import db

class StatusDiscount(db.Model):
    __tablename__ = "status_discounts"

    id_status_discount = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(100), nullable=False, unique=True)

    def __repr__(self):
        return f"<StatusDiscount {self.description}>"
