from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_invoices import StatusInvoice


class StatusInvoicesService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del estatus de factura")

        name_status = (data.get("name_status") or "").strip()
        if not name_status:
            raise ValueError("name_status es requerido")

        status = StatusInvoice(name_status=name_status)

        db.session.add(status)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el estatus de factura")

        return status

    @staticmethod
    def get_status(id_status):
        return StatusInvoice.query.get(id_status)

    @staticmethod
    def update_status(id_status, data):
        status = StatusInvoice.query.get(id_status)
        if not status:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name_status" in data and data["name_status"] is not None:
            status.name_status = str(data["name_status"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el estatus de factura")

        return status

    @staticmethod
    def delete_status(id_status):
        status = StatusInvoice.query.get(id_status)
        if not status:
            return None

        db.session.delete(status)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return StatusInvoice.query.order_by(StatusInvoice.id_status.asc()).all()
