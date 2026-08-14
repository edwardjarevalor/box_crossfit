from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_reservations import StatusReservation


class StatusReservationsService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del estatus de reservacion")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        status = StatusReservation(
            name=name,
            description=data.get("description"),
        )

        db.session.add(status)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el estatus: name debe ser unico")

        return status

    @staticmethod
    def get_status(id_status_reservation):
        return StatusReservation.query.get(id_status_reservation)

    @staticmethod
    def update_status(id_status_reservation, data):
        status = StatusReservation.query.get(id_status_reservation)
        if not status:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            status.name = str(data["name"]).strip()
        if "description" in data:
            status.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el estatus: name debe ser unico")

        return status

    @staticmethod
    def delete_status(id_status_reservation):
        status = StatusReservation.query.get(id_status_reservation)
        if not status:
            return None

        db.session.delete(status)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return StatusReservation.query.order_by(StatusReservation.id_status_reservation.asc()).all()
