from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.wod_types import WodType


class WodTypesService:

    @staticmethod
    def create_wod_type(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del tipo de WOD")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        item = WodType(
            name=name,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el tipo de WOD: name debe ser unico")

        return item

    @staticmethod
    def get_wod_type(id_wod_type):
        return WodType.query.get(id_wod_type)

    @staticmethod
    def update_wod_type(id_wod_type, data):
        item = WodType.query.get(id_wod_type)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            item.name = str(data["name"]).strip()
        if "description" in data:
            item.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el tipo de WOD: name debe ser unico")

        return item

    @staticmethod
    def delete_wod_type(id_wod_type):
        item = WodType.query.get(id_wod_type)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_wod_types():
        return WodType.query.order_by(WodType.id_wod_type.asc()).all()
