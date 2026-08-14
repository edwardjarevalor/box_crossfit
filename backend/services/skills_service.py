from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.skills import Skill
from backend.models.status_skills import StatusSkill


class SkillsService:

    @staticmethod
    def _default_status_id():
        item = (
            StatusSkill.query.filter(StatusSkill.name_status.in_(["Active", "Activo"]))
            .order_by(StatusSkill.id_status.asc())
            .first()
        )
        if not item:
            item = StatusSkill.query.order_by(StatusSkill.id_status.asc()).first()
        return item.id_status if item else None

    @staticmethod
    def create_skill(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del bloque skill")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_status = data.get("id_status")
        if id_status in (None, ""):
            id_status = SkillsService._default_status_id()

        item = Skill(
            name=name,
            id_status=id_status,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el bloque skill")

        return item

    @staticmethod
    def get_skill(id_skill):
        return Skill.query.get(id_skill)

    @staticmethod
    def update_skill(id_skill, data):
        item = Skill.query.get(id_skill)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            item.name = str(data["name"]).strip()
        if "description" in data:
            item.description = data["description"]
        if "id_status" in data:
            item.id_status = data["id_status"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el bloque skill")

        return item

    @staticmethod
    def delete_skill(id_skill):
        item = Skill.query.get(id_skill)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_skills():
        return Skill.query.order_by(Skill.id_skill.asc()).all()
