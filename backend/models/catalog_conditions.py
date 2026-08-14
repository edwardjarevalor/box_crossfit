from backend.app.extensions import db

class CatalogCondition(db.Model):
    __tablename__ = "catalog_conditions"

    id_condition = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<CatalogCondition {self.name}>"
