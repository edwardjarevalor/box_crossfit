from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.catalog_conditions import CatalogCondition


class CatalogConditionsService:

    @staticmethod
    def create_condition(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la condicion")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        condition = CatalogCondition(name=name)
        db.session.add(condition)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la condicion")

        return condition

    @staticmethod
    def get_condition(id_condition):
        return CatalogCondition.query.get(id_condition)

    @staticmethod
    def update_condition(id_condition, data):
        condition = CatalogCondition.query.get(id_condition)
        if not condition:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            condition.name = str(data["name"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la condicion")

        return condition

    @staticmethod
    def delete_condition(id_condition):
        condition = CatalogCondition.query.get(id_condition)
        if not condition:
            return None

        db.session.delete(condition)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se puede eliminar: hay condiciones medicas usando este catalogo")

        return True

    @staticmethod
    def list_conditions():
        return CatalogCondition.query.order_by(CatalogCondition.id_condition.asc()).all()
