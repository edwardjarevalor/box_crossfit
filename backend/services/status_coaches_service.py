from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_coaches import StatusCoach


class StatusCoachesService:

    @staticmethod
    def create_status(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del estatus del coach")

        description = (data.get("description") or "").strip()
        if not description:
            raise ValueError("description es requerido")

        status = StatusCoach(description=description)
        db.session.add(status)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el estatus del coach: description debe ser unico")

        return status

    @staticmethod
    def get_status(id_status_coach):
        return StatusCoach.query.get(id_status_coach)

    @staticmethod
    def update_status(id_status_coach, data):
        status = StatusCoach.query.get(id_status_coach)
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
            raise ValueError("No se pudo actualizar el estatus del coach: description debe ser unico")

        return status

    @staticmethod
    def delete_status(id_status_coach):
        status = StatusCoach.query.get(id_status_coach)
        if not status:
            return None

        db.session.delete(status)
        db.session.commit()
        return True

    @staticmethod
    def list_statuses():
        return StatusCoach.query.order_by(StatusCoach.id_status_coach.asc()).all()
