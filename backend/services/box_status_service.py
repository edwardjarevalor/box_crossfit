from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.box_status import BoxStatus


class BoxStatusService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de box_status")

        description = (data.get("description") or "").strip()
        if not description:
            raise ValueError("description es requerido")

        item = BoxStatus(description=description)
        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear box_status")

        return item

    @staticmethod
    def get_status(id_box_status):
        return BoxStatus.query.get(id_box_status)

    @staticmethod
    def update_status(id_box_status, data):
        item = BoxStatus.query.get(id_box_status)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "description" in data and data["description"] is not None:
            item.description = str(data["description"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar box_status")

        return item

    @staticmethod
    def delete_status(id_box_status):
        item = BoxStatus.query.get(id_box_status)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return BoxStatus.query.order_by(BoxStatus.id_box_status.asc()).all()
