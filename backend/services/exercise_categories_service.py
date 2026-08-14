from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.exercise_categories import ExerciseCategory


class ExerciseCategoriesService:

    @staticmethod
    def create_category(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la categoria")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        category = ExerciseCategory(
            name=name,
            description=data.get("description"),
        )

        db.session.add(category)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la categoria: name debe ser unico")

        return category

    @staticmethod
    def get_category(id_category):
        return ExerciseCategory.query.get(id_category)

    @staticmethod
    def update_category(id_category, data):
        category = ExerciseCategory.query.get(id_category)
        if not category:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            category.name = str(data["name"]).strip()
        if "description" in data:
            category.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la categoria: name debe ser unico")

        return category

    @staticmethod
    def delete_category(id_category):
        category = ExerciseCategory.query.get(id_category)
        if not category:
            return None

        db.session.delete(category)
        db.session.commit()
        return True

    @staticmethod
    def list_categories():
        return ExerciseCategory.query.order_by(ExerciseCategory.id_category.asc()).all()
