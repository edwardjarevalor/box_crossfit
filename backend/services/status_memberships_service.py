from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_memberships import StatusMembership


class StatusMembershipsService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del estatus de membresia")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        status = StatusMembership(
            name=name,
            description=data.get("description"),
        )

        db.session.add(status)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el estatus de membresia: name debe ser unico")

        return status

    @staticmethod
    def get_status(id_status_membership):
        return StatusMembership.query.get(id_status_membership)

    @staticmethod
    def update_status(id_status_membership, data):
        status = StatusMembership.query.get(id_status_membership)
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
            raise ValueError("No se pudo actualizar el estatus de membresia: name debe ser unico")

        return status

    @staticmethod
    def delete_status(id_status_membership):
        status = StatusMembership.query.get(id_status_membership)
        if not status:
            return None

        db.session.delete(status)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return StatusMembership.query.order_by(StatusMembership.id_status_membership.asc()).all()
