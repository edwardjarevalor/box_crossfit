from backend.app.extensions import db

class StatusPlanning(db.Model):
    __tablename__ = "status_planning"

    id_status_planning = db.Column(db.Integer, primary_key=True)

    # Ejemplos:
    # - "Pending"
    # - "Approved"
    # - "Published"
    # - "Archived"
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    planning_items = db.relationship(
        "PlanningControl",
        backref="status_planning",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<StatusPlanning {self.name}>"
