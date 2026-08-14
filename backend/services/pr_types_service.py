from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.pr_types import PrType


class PrTypesService:

    @staticmethod
    def create_pr_type(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del tipo de PR")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        item = PrType(
            name=name,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el tipo de PR: name debe ser unico")

        return item

    @staticmethod
    def get_pr_type(id_pr_type):
        return PrType.query.get(id_pr_type)

    @staticmethod
    def update_pr_type(id_pr_type, data):
        item = PrType.query.get(id_pr_type)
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
            raise ValueError("No se pudo actualizar el tipo de PR: name debe ser unico")

        return item

    @staticmethod
    def delete_pr_type(id_pr_type):
        item = PrType.query.get(id_pr_type)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_pr_types():
        return PrType.query.order_by(PrType.id_pr_type.asc()).all()
