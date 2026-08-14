from backend.app.extensions import db

class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id_profile = db.Column(db.Integer, primary_key=True)

    # Relaciones principales
    id_user = db.Column(db.Integer, db.ForeignKey("users.id_user"), nullable=False)
    id_athlete = db.Column(db.Integer, db.ForeignKey("athletes.id_athlete"))
    id_coach = db.Column(db.Integer, db.ForeignKey("coaches.id_coach"))

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<UserProfile user={self.id_user}>"
