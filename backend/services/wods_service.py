from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.wod_types import WodType
from backend.models.wods import Wod


class WodsService:

    @staticmethod
    def _default_wod_type_id():
        item = (
            WodType.query.filter(WodType.name.in_(["For Time", "AMRAP", "General"]))
            .order_by(WodType.id_wod_type.asc())
            .first()
        )
        if not item:
            item = WodType.query.order_by(WodType.id_wod_type.asc()).first()
        return item.id_wod_type if item else None

    @staticmethod
    def create_wod(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del WOD")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_wod_type = data.get("id_wod_type")
        if id_wod_type in (None, ""):
            id_wod_type = WodsService._default_wod_type_id()

        if not id_wod_type:
            raise ValueError("No existe tipo de WOD para asignar")

        item = Wod(
            name=name,
            description=data.get("description"),
            id_wod_type=id_wod_type,
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el WOD: valida tipo de WOD")

        return item

    @staticmethod
    def get_wod(id_wod):
        return Wod.query.get(id_wod)

    @staticmethod
    def update_wod(id_wod, data):
        item = Wod.query.get(id_wod)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            item.name = str(data["name"]).strip()
        if "description" in data:
            item.description = data["description"]
        if "id_wod_type" in data:
            item.id_wod_type = data["id_wod_type"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el WOD")

        return item

    @staticmethod
    def delete_wod(id_wod):
        item = Wod.query.get(id_wod)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_wods():
        return Wod.query.order_by(Wod.id_wod.asc()).all()
