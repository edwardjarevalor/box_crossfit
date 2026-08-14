from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_classes import StatusClass


class StatusClassesService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del estatus")

        description = (data.get("description") or "").strip()
        if not description:
            raise ValueError("description es requerido")

        status = StatusClass(description=description)
        db.session.add(status)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el estatus: description debe ser unico")

        return status

    @staticmethod
    def get_status(id_status_class):
        return StatusClass.query.get(id_status_class)

    @staticmethod
    def update_status(id_status_class, data):
        status = StatusClass.query.get(id_status_class)
        if not status:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "description" in data and data["description"] is not None:
            status.description = str(data["description"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el estatus: description debe ser unico")

        return status

    @staticmethod
    def delete_status(id_status_class):
        status = StatusClass.query.get(id_status_class)
        if not status:
            return None

        db.session.delete(status)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return StatusClass.query.order_by(StatusClass.id_status_class.asc()).all()
