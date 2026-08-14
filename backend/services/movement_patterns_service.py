from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.movement_pattern import MovementPattern


class MovementPatternsService:

    @staticmethod
    def create_pattern(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del patron de movimiento")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        item = MovementPattern(
            name=name,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el patron de movimiento: name debe ser unico")

        return item

    @staticmethod
    def get_pattern(id_pattern):
        return MovementPattern.query.get(id_pattern)

    @staticmethod
    def update_pattern(id_pattern, data):
        item = MovementPattern.query.get(id_pattern)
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
            raise ValueError("No se pudo actualizar el patron de movimiento: name debe ser unico")

        return item

    @staticmethod
    def delete_pattern(id_pattern):
        item = MovementPattern.query.get(id_pattern)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_patterns():
        return MovementPattern.query.order_by(MovementPattern.id_pattern.asc()).all()
