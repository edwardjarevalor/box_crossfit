from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.progression_levels import ProgressionLevel


class ProgressionLevelsService:

    @staticmethod
    def create_level(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del nivel de progresion")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        item = ProgressionLevel(
            name=name,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el nivel de progresion: name debe ser unico")

        return item

    @staticmethod
    def get_level(id_progression):
        return ProgressionLevel.query.get(id_progression)

    @staticmethod
    def update_level(id_progression, data):
        item = ProgressionLevel.query.get(id_progression)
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
            raise ValueError("No se pudo actualizar el nivel de progresion: name debe ser unico")

        return item

    @staticmethod
    def delete_level(id_progression):
        item = ProgressionLevel.query.get(id_progression)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_levels():
        return ProgressionLevel.query.order_by(ProgressionLevel.id_progression.asc()).all()
