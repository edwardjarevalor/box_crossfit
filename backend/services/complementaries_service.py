from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.complementary import Complementary
from backend.models.status_complementaries import StatusComplementary


class ComplementariesService:

    @staticmethod
    def _default_status_id():
        item = (
            StatusComplementary.query.filter(
                StatusComplementary.name_status.in_(["Active", "Activo"])
            )
            .order_by(StatusComplementary.id_status.asc())
            .first()
        )
        if not item:
            item = StatusComplementary.query.order_by(StatusComplementary.id_status.asc()).first()
        return item.id_status if item else None

    @staticmethod
    def create_complementary(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del bloque complementary")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_status = data.get("id_status")
        if id_status in (None, ""):
            id_status = ComplementariesService._default_status_id()

        item = Complementary(
            name=name,
            id_status=id_status,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el bloque complementary")

        return item

    @staticmethod
    def get_complementary(id_complementary):
        return Complementary.query.get(id_complementary)

    @staticmethod
    def update_complementary(id_complementary, data):
        item = Complementary.query.get(id_complementary)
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
            raise ValueError("No se pudo actualizar el bloque complementary")

        return item

    @staticmethod
    def delete_complementary(id_complementary):
        item = Complementary.query.get(id_complementary)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_complementaries():
        return Complementary.query.order_by(Complementary.id_complementary.asc()).all()
