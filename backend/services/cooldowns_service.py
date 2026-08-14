from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_cooldowns import StatusCooldown
from backend.models.cooldowns import Cooldown


class CooldownsService:

    @staticmethod
    def _default_status_id():
        item = (
            StatusCooldown.query.filter(StatusCooldown.name_status.in_(["Active", "Activo"]))
            .order_by(StatusCooldown.id_status.asc())
            .first()
        )
        if not item:
            item = StatusCooldown.query.order_by(StatusCooldown.id_status.asc()).first()
        return item.id_status if item else None

    @staticmethod
    def create_cooldown(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del cooldown")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_status = data.get("id_status")
        if id_status in (None, ""):
            id_status = CooldownsService._default_status_id()

        item = Cooldown(
            name=name,
            id_status=id_status,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el cooldown")

        return item

    @staticmethod
    def get_cooldown(id_cooldown):
        return Cooldown.query.get(id_cooldown)

    @staticmethod
    def update_cooldown(id_cooldown, data):
        item = Cooldown.query.get(id_cooldown)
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
            raise ValueError("No se pudo actualizar el cooldown")

        return item

    @staticmethod
    def delete_cooldown(id_cooldown):
        item = Cooldown.query.get(id_cooldown)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_cooldowns():
        return Cooldown.query.order_by(Cooldown.id_cooldown.asc()).all()
