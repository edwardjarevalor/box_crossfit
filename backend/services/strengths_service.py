from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_strengths import StatusStrength
from backend.models.strengths import Strength


class StrengthsService:

    @staticmethod
    def _default_status_id():
        item = (
            StatusStrength.query.filter(StatusStrength.name_status.in_(["Active", "Activo"]))
            .order_by(StatusStrength.id_status.asc())
            .first()
        )
        if not item:
            item = StatusStrength.query.order_by(StatusStrength.id_status.asc()).first()
        return item.id_status if item else None

    @staticmethod
    def create_strength(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del bloque strength")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_status = data.get("id_status")
        if id_status in (None, ""):
            id_status = StrengthsService._default_status_id()

        item = Strength(
            name=name,
            id_status=id_status,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el bloque strength")

        return item

    @staticmethod
    def get_strength(id_strength):
        return Strength.query.get(id_strength)

    @staticmethod
    def update_strength(id_strength, data):
        item = Strength.query.get(id_strength)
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
            raise ValueError("No se pudo actualizar el bloque strength")

        return item

    @staticmethod
    def delete_strength(id_strength):
        item = Strength.query.get(id_strength)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_strengths():
        return Strength.query.order_by(Strength.id_strength.asc()).all()
