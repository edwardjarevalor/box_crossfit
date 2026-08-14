from backend.app.extensions import db
from .type_memberships import TypeMembership
from .status_memberships import StatusMembership
from .athletes import Athlete


membership_members = db.Table(
    "membership_members",
    db.Column("id_membership", db.Integer, db.ForeignKey("memberships.id_membership"), primary_key=True),
    db.Column("id_athlete", db.Integer, db.ForeignKey("athletes.id_athlete"), primary_key=True),
)


class Membership(db.Model):
    __tablename__ = "memberships"

    id_membership = db.Column(db.Integer, primary_key=True)

    id_type = db.Column(
        db.Integer,
        db.ForeignKey("type_memberships.id_type"),
        nullable=False
    )

    id_status = db.Column(
        db.Integer,
        db.ForeignKey("status_memberships.id_status_membership"),
        nullable=False
    )

    id_athlete = db.Column(
        db.Integer,
        db.ForeignKey("athletes.id_athlete"),
        nullable=False
    )

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    type = db.relationship("TypeMembership", backref="memberships")
    status = db.relationship("StatusMembership", back_populates="memberships")
    athlete = db.relationship("Athlete", backref="memberships")
    members = db.relationship("Athlete", secondary=membership_members, backref="group_memberships")

    def to_dict(self):
        payload = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        payload["member_ids"] = [member.id_athlete for member in self.members] or [self.id_athlete]
        if payload.get("start_date") is not None:
            payload["start_date"] = payload["start_date"].isoformat()
        if payload.get("end_date") is not None:
            payload["end_date"] = payload["end_date"].isoformat()
        return payload

    def __repr__(self):
        return f"<Membership {self.id_membership}>"
