from backend.app.extensions import db

class BlockType(db.Model):
    __tablename__ = "block_types"

    id_block_type = db.Column(db.Integer, primary_key=True)

    # Tipo de bloque (ej: "Warmup", "Strength", "Skill", "WOD", "Complementary")
    name = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(255))

    # Relación con planning_control
    planning_blocks = db.relationship(
        "PlanningControl",
        backref="block_type",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<BlockType {self.name}>"
