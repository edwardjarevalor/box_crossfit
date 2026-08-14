from backend.app.extensions import db

class MembershipType(db.Model):
    __tablename__ = "membership_types"

    id_membership_type = db.Column(db.Integer, primary_key=True)

    # Ejemplos: "Mensual", "Trimestral", "Drop-In"
    name = db.Column(db.String(100), nullable=False, unique=True)

    duration_days = db.Column(db.Integer, nullable=False)

    description = db.Column(db.String(255))

    def __repr__(self):
        return f"<MembershipType {self.name}>"
