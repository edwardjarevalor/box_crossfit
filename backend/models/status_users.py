from backend.app.extensions import db

class StatusUser(db.Model):
    __tablename__ = "status_users"   # ← CORREGIDO (plural)

    id_status_user = db.Column(db.Integer, primary_key=True)

    # Ejemplos: "Active", "Inactive", "Suspended"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    def __repr__(self):
        return f"<StatusUser {self.name}>"
