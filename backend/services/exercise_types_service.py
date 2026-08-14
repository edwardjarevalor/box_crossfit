from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.exercise_types import ExerciseType


class ExerciseTypesService:

    @staticmethod
    def create_type(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del tipo de ejercicio")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        item = ExerciseType(
            name=name,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el tipo de ejercicio: name debe ser unico")

        return item

    @staticmethod
    def get_type(id_type):
        return ExerciseType.query.get(id_type)

    @staticmethod
    def update_type(id_type, data):
        item = ExerciseType.query.get(id_type)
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
            raise ValueError("No se pudo actualizar el tipo de ejercicio: name debe ser unico")

        return item

    @staticmethod
    def delete_type(id_type):
        item = ExerciseType.query.get(id_type)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_types():
        return ExerciseType.query.order_by(ExerciseType.id_type.asc()).all()
