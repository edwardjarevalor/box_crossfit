from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.classes import Class
from backend.models.reservations import Reservation
from backend.models.schedules import Schedule
from backend.models.status_reservations import StatusReservation


class ReservationsService:

    @staticmethod
    def _parse_date(value):
        if value in (None, ""):
            raise ValueError("reservation_date es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("reservation_date debe tener formato YYYY-MM-DD")

    @staticmethod
    def create_reservation(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la reservacion")

        required_fields = ["id_athlete", "id_class", "id_schedule", "id_status", "reservation_date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        ReservationsService._validate_references(
            data.get("id_athlete"), data.get("id_class"), data.get("id_schedule"), actor
        )
        reservation = Reservation(
            id_athlete=data.get("id_athlete"),
            id_class=data.get("id_class"),
            id_schedule=data.get("id_schedule"),
            id_status=data.get("id_status"),
            reservation_date=ReservationsService._parse_date(data.get("reservation_date")),
        )

        db.session.add(reservation)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la reservacion: valida atleta, clase y estatus")

        return reservation

    @staticmethod
    def get_reservation(id_reservation, actor=None):
        return ReservationsService._query_in_scope(actor).filter(
            Reservation.id_reservation == id_reservation
        ).first()

    @staticmethod
    def update_reservation(id_reservation, data, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        ReservationsService._validate_references(
            data.get("id_athlete", reservation.id_athlete),
            data.get("id_class", reservation.id_class),
            data.get("id_schedule", reservation.id_schedule),
            actor,
        )
        for field in ("id_athlete", "id_class", "id_schedule", "id_status"):
            if field in data:
                setattr(reservation, field, data[field])

        if "reservation_date" in data:
            reservation.reservation_date = ReservationsService._parse_date(data.get("reservation_date"))

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la reservacion: valida atleta, clase y estatus")

        return reservation

    @staticmethod
    def cancel_reservation(id_reservation, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        cancelled_status = (
            StatusReservation.query.filter(
                StatusReservation.name.in_(["Cancelled", "Canceled", "Cancelada", "Cancelado"])
            )
            .order_by(StatusReservation.id_status_reservation.asc())
            .first()
        )

        if not cancelled_status:
            raise ValueError("No existe un estatus de cancelacion en status_reservations")

        reservation.id_status = cancelled_status.id_status_reservation
        db.session.commit()
        return reservation

    @staticmethod
    def delete_reservation(id_reservation, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        db.session.delete(reservation)
        db.session.commit()
        return True

    @staticmethod
    def list_reservations(actor=None):
        return ReservationsService._query_in_scope(actor).order_by(
            Reservation.id_reservation.asc()
        ).all()

    @staticmethod
    def _query_in_scope(actor=None):
        query = Reservation.query
        if actor is not None:
            query = query.join(Athlete).join(Class).filter(
                Athlete.id_box == actor.id_box,
                Class.id_box == actor.id_box,
            )
        return query

    @staticmethod
    def _validate_references(id_athlete, id_class, id_schedule, actor=None):
        athlete = Athlete.query.get(id_athlete)
        class_item = Class.query.get(id_class)
        schedule = Schedule.query.get(id_schedule)
        if not athlete:
            raise ValueError("El atleta seleccionado no existe")
        if not class_item:
            raise ValueError("La clase seleccionada no existe")
        if not schedule or schedule.id_class != class_item.id_class:
            raise ValueError("El horario seleccionado no pertenece a la clase")
        if actor is not None and athlete.id_box != actor.id_box:
            raise ValueError("El atleta seleccionado no pertenece a tu box")
        if actor is not None and class_item.id_box != actor.id_box:
            raise ValueError("La clase seleccionada no pertenece a tu box")
